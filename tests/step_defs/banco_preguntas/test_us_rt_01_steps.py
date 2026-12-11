"""Steps BDD de `US-RT-01`: una pregunta en uso no se reescribe ni se da de baja (escenarios `@backend`)."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from sqlalchemy import text

from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.inc6._helpers import (
    cerrar_pregunta_actual,
    finalizar_sesion,
    headers_de,
    iniciar_sesion,
    mostrar_opciones,
)
from tests.step_defs.actividad_evaluativa._constancia_api import finalizar, iniciar
from tests.step_defs.actividad_evaluativa._eliminacion_api import (
    limpiar,
    pedir,
    preparar_aula,
)

pytestmark = pytest.mark.historia("US-RT-01")

scenarios("../../features/banco_preguntas/US-RT-01-pregunta-en-uso.feature")

OPCIONES = ["París", "Londres", "Roma", "Madrid"]


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture(autouse=True)
def base_limpia():
    run(limpiar())
    yield
    run(limpiar())


@pytest.fixture
def ctx():
    return {}


async def _banco_id(aula) -> str:
    async with unidad_de_trabajo() as session:
        fila = await session.execute(
            text("SELECT id FROM banco WHERE materia_id = :m"), {"m": aula.materia_id}
        )
        return str(fila.scalar_one())


async def _listado(ctx) -> list[dict]:
    aula = ctx["aula"]
    respuesta = await pedir("GET", f"/bancos/{await _banco_id(aula)}/preguntas", aula.docente)
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()["preguntas"]


async def _crear_preguntas(ctx, cantidad: int, tema: str) -> list[dict]:
    aula = ctx["aula"]
    banco_id = await _banco_id(aula)
    creadas = []
    for i in range(cantidad):
        respuesta = await pedir(
            "POST",
            "/preguntas/verdadero-falso",
            aula.docente,
            json={
                "banco_id": banco_id,
                "texto": f"{tema} {i}",
                "unidad_tematica": "Unidad 1",
                "tema": tema,
                "dificultad": "medio",
                "importancia": "alto",
                "respuesta_correcta": True,
            },
        )
        assert respuesta.status_code == 201, respuesta.text
        creadas.append(respuesta.json())
    return creadas


async def _crear_om(ctx, tema: str = "Capitales") -> dict:
    aula = ctx["aula"]
    respuesta = await pedir(
        "POST",
        "/preguntas/opcion-multiple",
        aula.docente,
        json={
            "banco_id": await _banco_id(aula),
            "texto": "¿Capital de Francia?",
            "unidad_tematica": "Unidad 1",
            "tema": tema,
            "dificultad": "medio",
            "importancia": "alto",
            "opciones": [{"texto": o, "es_correcta": o == "París"} for o in OPCIONES],
        },
    )
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()


async def _actividad(ctx, cantidad: int, tema: str | None, estado: str = "abierta") -> str:
    aula = ctx["aula"]
    ahora = datetime.now(UTC)
    desde, hasta = {
        "abierta": (-1, 1),
        "vencida": (-2, -1),
    }.get(estado, (-1, 1))
    creada = await pedir(
        "POST",
        "/actividades",
        aula.docente,
        json={
            "materia_id": aula.materia_id,
            "fecha_apertura": (ahora + timedelta(days=desde)).isoformat(),
            "fecha_cierre": (ahora + timedelta(days=hasta)).isoformat(),
            "cantidad_preguntas": cantidad,
            "cantidad_intentos_permitidos": 1,
            "titulo": "Parcial RT",
            "comisiones_ids": [aula.comision_id],
            **({"unidad_tematica": "Unidad 1", "tema": tema} if tema else {}),
        },
    )
    assert creada.status_code == 201, creada.text
    actividad_id = creada.json()["id"]
    if estado == "cerrada":
        assert (
            await pedir("POST", f"/actividades/{actividad_id}/cerrar", aula.docente)
        ).status_code == 200
    if estado == "eliminada":
        eliminada = await pedir(
            "POST",
            f"/actividades/{actividad_id}/eliminar",
            aula.docente,
            json={"avisar_estudiantes": False},
        )
        assert eliminada.status_code == 204, eliminada.text
    return actividad_id


def _edicion(pregunta: dict, **cambios) -> dict:
    base = {
        "texto": pregunta["texto"],
        "unidad_tematica": pregunta["unidad_tematica"],
        "tema": pregunta["tema"],
        "dificultad": pregunta["dificultad"],
        "importancia": pregunta["importancia"],
    }
    if "opciones" in pregunta:
        base["opciones"] = pregunta["opciones"]
    else:
        base["respuesta_correcta"] = pregunta["respuesta_correcta"]
    return {**base, **cambios}


def _put(ctx, pregunta: dict, **cambios):
    return run(
        pedir(
            "PUT",
            f"/preguntas/{pregunta['id']}",
            ctx["aula"].docente,
            json=_edicion(pregunta, **cambios),
        )
    )


def _delete(ctx, pregunta: dict, headers=None):
    return run(pedir("DELETE", f"/preguntas/{pregunta['id']}", headers or ctx["aula"].docente))


def _activa(pregunta_id: str) -> bool | None:
    async def consulta():
        async with unidad_de_trabajo() as session:
            fila = await session.execute(
                text("SELECT activa FROM pregunta_plantilla WHERE id = :id"), {"id": pregunta_id}
            )
            return fila.scalar_one_or_none()

    return run(consulta())


def _reordenadas(om: dict) -> list[dict]:
    return list(reversed(om["opciones"]))


# --- Antecedentes ------------------------------------------------------------------------------


@given("un docente asignado a una comisión de la materia, con estudiantes")
def aula(ctx):
    ctx["aula"] = run(preparar_aula())


@given("una pregunta activa")
def una_activa(ctx):
    ctx["pregunta"] = run(_crear_preguntas(ctx, 1, "Suelta"))[0]
    ctx["antes"] = run(_listado(ctx))


@given("una pregunta editada")
def una_editada(ctx):
    ctx["pregunta"] = run(_crear_preguntas(ctx, 1, "Editada"))[0]
    respuesta = _put(ctx, ctx["pregunta"], texto="Editada y corregida")
    assert respuesta.status_code == 200, respuesta.text
    ctx["nueva"] = respuesta.json()


# --- A. versiones -----------------------------------------------------------------------------


@given("un estudiante que eligió «París» en una pregunta y quedó correcta")
def respondio_paris(ctx):
    ctx["pregunta"] = run(_crear_om(ctx))
    actividad_id = run(_actividad(ctx, 1, "Capitales"))
    aula = ctx["aula"]
    evaluacion = run(iniciar(aula.estudiante, actividad_id))
    run(_responder_om(aula, evaluacion, 0))
    run(finalizar(aula.estudiante, evaluacion["id"]))
    ctx["evaluacion"] = evaluacion


async def _responder_om(aula, evaluacion: dict, indice: int) -> None:
    pregunta_id = evaluacion["preguntas_asignadas"][0]["pregunta_id"]
    respuesta = await pedir(
        "POST",
        f"/evaluaciones/{evaluacion['id']}/respuestas",
        aula.estudiante,
        json={"pregunta_id": pregunta_id, "contenido": {"opcion_indice": indice}},
    )
    assert respuesta.status_code in (200, 201), respuesta.text


@given("un estudiante con una evaluación iniciada que incluye la pregunta")
def evaluacion_iniciada(ctx):
    ctx["pregunta"] = run(_crear_om(ctx))
    actividad_id = run(_actividad(ctx, 1, "Capitales"))
    ctx["evaluacion"] = run(iniciar(ctx["aula"].estudiante, actividad_id))


@when("el docente reordena las opciones de la pregunta")
def reordena(ctx):
    respuesta = _put(ctx, ctx["pregunta"], opciones=_reordenadas(ctx["pregunta"]))
    assert respuesta.status_code == 200, respuesta.text


@when("el docente reordena las opciones y el estudiante responde")
def reordena_y_responde(ctx):
    respuesta = _put(ctx, ctx["pregunta"], opciones=_reordenadas(ctx["pregunta"]))
    assert respuesta.status_code == 200, respuesta.text
    run(_responder_om(ctx["aula"], ctx["evaluacion"], 0))
    run(finalizar(ctx["aula"].estudiante, ctx["evaluacion"]["id"]))


def _revision(ctx) -> dict:
    respuesta = run(
        pedir("GET", f"/evaluaciones/{ctx['evaluacion']['id']}/revision", ctx["aula"].estudiante)
    )
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()["detalle"][0]


@then("la revisión del estudiante sigue mostrando «París» y correcta")
def revision_intacta(ctx):
    detalle = _revision(ctx)
    assert detalle["opciones"][0] == "París"
    assert detalle["contenido_propio"] == {"opcion_indice": 0}
    assert detalle["es_correcta"] is True


@then("su respuesta se corrige contra las opciones que él vio")
def corrige_contra_lo_visto(ctx):
    detalle = _revision(ctx)
    assert detalle["opciones"][0] == "París" and detalle["es_correcta"] is True


@when("el docente cambia su texto")
def cambia_texto(ctx):
    respuesta = _put(ctx, ctx["pregunta"], texto="Texto nuevo")
    assert respuesta.status_code == 200, respuesta.text
    ctx["nueva"] = respuesta.json()


@then("existe una pregunta nueva, activa, con otro id y la misma posición en el listado")
def nueva_en_el_mismo_lugar(ctx):
    antes = [p["id"] for p in ctx["antes"]]
    despues = [p["id"] for p in run(_listado(ctx))]
    assert ctx["nueva"]["id"] != ctx["pregunta"]["id"] and ctx["nueva"]["activa"] is True
    assert despues == [ctx["nueva"]["id"] if i == ctx["pregunta"]["id"] else i for i in antes]


@then("la anterior queda inactiva con su contenido original")
def anterior_inactiva(ctx):
    assert _activa(ctx["pregunta"]["id"]) is False

    async def texto():
        async with unidad_de_trabajo() as session:
            fila = await session.execute(
                text("SELECT texto FROM pregunta_plantilla WHERE id = :id"),
                {"id": ctx["pregunta"]["id"]},
            )
            return fila.scalar_one()

    assert run(texto()) == ctx["pregunta"]["texto"]


@when("el docente guarda sin cambiar nada")
def guarda_igual(ctx):
    ctx["respuesta"] = _put(ctx, ctx["pregunta"])


@then("no se crea ninguna versión y se devuelve la misma pregunta")
def misma(ctx):
    assert ctx["respuesta"].status_code == 200
    assert ctx["respuesta"].json()["id"] == ctx["pregunta"]["id"]
    assert [p["id"] for p in run(_listado(ctx))] == [p["id"] for p in ctx["antes"]]


@when("un estudiante inicia una evaluación")
def inicia_evaluacion(ctx):
    actividad_id = run(_actividad(ctx, 1, "Editada"))
    ctx["evaluacion"] = run(iniciar(ctx["aula"].estudiante, actividad_id))


@then("el sorteo incluye la versión nueva y no la anterior")
def sorteo_nuevo(ctx):
    ids = [p["pregunta_id"] for p in ctx["evaluacion"]["preguntas_asignadas"]]
    assert ids == [ctx["nueva"]["id"]]


@when("llegan dos ediciones a la vez")
def dos_ediciones(ctx):
    ctx["respuestas"] = run(
        _dos_a_la_vez(ctx["aula"].docente, ctx["pregunta"], _edicion(ctx["pregunta"], texto="A"))
    )


async def _dos_a_la_vez(headers, pregunta, cuerpo):
    return await asyncio.gather(
        *[
            pedir("PUT", f"/preguntas/{pregunta['id']}", headers, json={**cuerpo, "texto": t})
            for t in ("A", "B")
        ]
    )


@then("una crea la versión nueva y la otra recibe 409")
def una_gana(ctx):
    assert sorted(r.status_code for r in ctx["respuestas"]) == [200, 409]


@then("hay una sola versión activa")
def una_activa_sola(ctx):
    assert len(run(_listado(ctx))) == len(ctx["antes"])


# --- B. baja en uso ---------------------------------------------------------------------------


@given("una actividad abierta que sortea 5 preguntas de un tema con exactamente 5 activas")
def justo_cinco(ctx):
    ctx["conjunto"] = run(_crear_preguntas(ctx, 5, "X"))
    run(_actividad(ctx, 5, "X"))


@given("una actividad abierta que sortea 5 preguntas de un tema con 6 activas")
def con_seis(ctx):
    ctx["conjunto"] = run(_crear_preguntas(ctx, 6, "X"))
    run(_actividad(ctx, 5, "X"))


@given("una actividad abierta que sortea 5 preguntas del tema X con exactamente 5 activas")
def cinco_del_tema_x(ctx):
    justo_cinco(ctx)


@given("una actividad abierta con el conjunto justo")
def conjunto_justo(ctx):
    justo_cinco(ctx)


@given(parsers.parse("una actividad {estado} que sortearía todas las preguntas del tema"))
def actividad_sin_inicio(ctx, estado):
    ctx["conjunto"] = run(_crear_preguntas(ctx, 5, "X"))
    run(_actividad(ctx, 5, "X", estado))


@given("una actividad abierta cuyo conjunto activo tiene menos preguntas que las que sortea")
def conjunto_corto(ctx):
    ctx["conjunto"] = run(_crear_preguntas(ctx, 5, "X"))
    ctx["actividad_id"] = run(_actividad(ctx, 5, "X"))

    async def dar_de_baja():
        async with unidad_de_trabajo() as session:
            await session.execute(
                text("UPDATE pregunta_plantilla SET activa = false WHERE id = :id"),
                {"id": ctx["conjunto"][0]["id"]},
            )

    run(dar_de_baja())


@when("el docente da de baja una de ellas")
@when("el docente da de baja una")
@when("el docente da de baja una pregunta del tema")
def baja_de_una(ctx):
    ctx["respuesta"] = _delete(ctx, ctx["conjunto"][0])


@then("se rechaza con 409 que nombra la actividad")
def rechazo_nombra_actividad(ctx):
    assert ctx["respuesta"].status_code == 409, ctx["respuesta"].text
    detalle = ctx["respuesta"].json()["detail"]
    assert detalle["codigo"] == "pregunta_en_uso" and "Parcial RT" in detalle["mensaje"]


@then("la pregunta sigue activa")
def sigue_activa(ctx):
    assert _activa(ctx["conjunto"][0]["id"]) is True


@then("se da de baja")
def se_dio_de_baja(ctx):
    assert ctx["respuesta"].status_code == 204, ctx["respuesta"].text
    assert _activa(ctx["conjunto"][0]["id"]) is False


@given(parsers.parse("una sesión en vivo {estado} que incluye la pregunta"))
def sesion_sin_terminar(ctx, estado):
    sesion_id = ctx["aula"].sesion_id
    if estado == "en curso":
        run(iniciar_sesion(sesion_id))
    ctx["conjunto"] = [_pregunta_de_la_sesion(ctx)]


@given(parsers.parse("una sesión en vivo {estado} que incluyó la pregunta"))
def sesion_terminada(ctx, estado):
    sesion_id = ctx["aula"].sesion_id
    ctx["conjunto"] = [_pregunta_de_la_sesion(ctx)]
    if estado == "finalizada":
        run(iniciar_sesion(sesion_id))
        run(mostrar_opciones(sesion_id))
        run(cerrar_pregunta_actual(sesion_id))
        run(finalizar_sesion(sesion_id))
    else:
        respuesta = run(
            pedir("POST", f"/sesiones-en-vivo/{sesion_id}/cancelar", ctx["aula"].docente)
        )
        assert respuesta.status_code == 200, respuesta.text


def _pregunta_de_la_sesion(ctx) -> dict:
    return run(_listado(ctx))[0]


@when("el docente intenta darla de baja")
@when("el docente da de baja la pregunta")
def baja_pregunta_de_sesion(ctx):
    ctx["respuesta"] = _delete(ctx, ctx["conjunto"][0])


@then("se rechaza con 409 que nombra la sesión")
def rechazo_nombra_sesion(ctx):
    assert ctx["respuesta"].status_code == 409, ctx["respuesta"].text
    assert "sesión en vivo" in ctx["respuesta"].json()["detail"]["mensaje"]


@when("el docente edita una de ellas pasándola al tema Y")
def edita_a_tema_y(ctx):
    ctx["respuesta"] = _put(ctx, ctx["conjunto"][0], tema="Y")


@then("se rechaza con 409 y no se crea ninguna versión")
def rechazo_sin_version(ctx):
    assert ctx["respuesta"].status_code == 409, ctx["respuesta"].text
    assert ctx["respuesta"].json()["detail"]["codigo"] == "pregunta_en_uso"
    assert _activa(ctx["conjunto"][0]["id"]) is True
    assert len([p for p in run(_listado(ctx)) if p["tema"] == "X"]) == 5


@when("el docente cambia solo el texto de una pregunta del conjunto")
def cambia_texto_del_conjunto(ctx):
    ctx["respuesta"] = _put(ctx, ctx["conjunto"][0], texto="Texto cambiado")


@then("se crea la versión nueva")
def se_crea_version(ctx):
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text
    assert ctx["respuesta"].json()["id"] != ctx["conjunto"][0]["id"]


# --- C. iniciar ---------------------------------------------------------------------------------


@when("un estudiante la inicia")
def estudiante_inicia(ctx):
    ctx["respuesta"] = run(
        pedir(
            "POST",
            "/evaluaciones",
            ctx["aula"].estudiante,
            json={"actividad_id": ctx["actividad_id"]},
        )
    )


@then("recibe 409 con el motivo y no se crea ninguna evaluación")
def inicio_rechazado(ctx):
    assert ctx["respuesta"].status_code == 409, ctx["respuesta"].text

    async def evaluaciones():
        async with unidad_de_trabajo() as session:
            fila = await session.execute(
                text("SELECT count(*) FROM events WHERE aggregate_type = 'Evaluacion'")
            )
            return fila.scalar_one()

    assert run(evaluaciones()) == 0


# --- Autorización -------------------------------------------------------------------------------


@given("un docente sin la materia de la pregunta")
def docente_ajeno(ctx):
    import uuid

    from src.shared.entities.tipo_perfil import TipoPerfil

    ctx["pregunta"] = run(_crear_preguntas(ctx, 1, "Suelta"))[0]
    ctx["ajeno"] = headers_de(uuid.uuid4(), TipoPerfil.DOCENTE)


@when(parsers.parse("intenta {operacion}"))
def intenta(ctx, operacion):
    if operacion == "editarla":
        ctx["respuesta"] = run(
            pedir(
                "PUT",
                f"/preguntas/{ctx['pregunta']['id']}",
                ctx["ajeno"],
                json=_edicion(ctx["pregunta"], texto="x"),
            )
        )
    else:
        ctx["respuesta"] = _delete(ctx, ctx["pregunta"], ctx["ajeno"])


@then("recibe 403")
def recibe_403(ctx):
    assert ctx["respuesta"].status_code == 403, ctx["respuesta"].text
