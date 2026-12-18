"""Steps BDD de `US-13.2.3`: dejar la materia y cambiar de comisión, contra la API."""

from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from sqlalchemy import text

from src.identidad.entities.comision import Comision
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.repositories.comision_repository import SQLAlchemyComisionRepository
from src.identidad.frameworks.repositories.usuario_repository import SQLAlchemyUsuarioRepository
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.conftest import asignar_docente_a_comision_existente
from tests.integration.identidad.api._apoyo_de_alta_y_baja import (
    CLAVE,
    admin_suelto,
    contar,
    limpiar_todo,
    pedir,
)
from tests.integration.inc6._helpers import headers_de
from tests.step_defs.actividad_evaluativa import _constancia_api as evaluaciones
from tests.step_defs.actividad_evaluativa._eliminacion_api import crear_actividad

pytestmark = pytest.mark.historia("US-13.2.3")

scenarios("../../features/identidad/US-13.2.3-dejar-y-cambiar.feature")

COMISIONES = "/identidad/estudiante/comisiones"
INSCRIPCIONES = "/identidad/estudiante/inscripciones"
CAMBIO = f"{INSCRIPCIONES}/cambio"


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture(autouse=True)
def base_limpia():
    run(limpiar_todo())
    yield
    run(limpiar_todo())


@pytest.fixture
def ctx() -> dict[str, Any]:
    return {}


async def _materia(nombre: str | None = None) -> str:
    creada = await pedir(
        "POST", "/materias", admin_suelto(), json={"nombre": nombre or f"M {uuid.uuid4()}"}
    )
    assert creada.status_code == 201, creada.text
    return creada.json()["id"]


async def _comision(materia_id: str, horario: str, docente: str | None) -> str:
    """Una comisión abierta de la materia, con un docente de ese nombre o sin ninguno."""
    async with unidad_de_trabajo() as session:
        usuarios = SQLAlchemyUsuarioRepository(session)
        admin = Usuario.crear(
            "Admin", f"a.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        await usuarios.guardar(admin)
        comisiones = SQLAlchemyComisionRepository(session)
        comision = Comision.crear(uuid.UUID(materia_id), horario, admin.id)
        await comisiones.guardar(comision)
        if docente is not None:
            persona = Usuario.crear(
                docente, f"d.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE
            )
            await usuarios.guardar(persona)
            comision.asignar_docente(persona.id)
            await comisiones.actualizar(comision)
    return str(comision.id)


def _nueva(
    horario: str = "lu 10-12", materia: str | None = None, docente: str | None = "Docente"
) -> str:
    return run(_comision(materia or run(_materia()), horario, docente))


async def _sql(sentencia: str, **params: Any) -> list[Any]:
    async with unidad_de_trabajo() as session:
        resultado = await session.execute(text(sentencia), params)
        return list(resultado.all()) if resultado.returns_rows else []


def _cerrar(comision: str) -> None:
    run(
        _sql(
            "UPDATE comision SET cerrada = true, cerrada_en = now() WHERE id = CAST(:id AS uuid)",
            id=comision,
        )
    )


def _deshabilitar(tabla: str, id_: str) -> None:
    run(_sql(f"UPDATE {tabla} SET activa = false WHERE id = CAST(:id AS uuid)", id=id_))


def _materia_de(comision: str) -> str:
    filas = run(_sql("SELECT materia_id FROM comision WHERE id = CAST(:id AS uuid)", id=comision))
    return str(filas[0][0])


def _estudiante() -> tuple[str, dict[str, str]]:
    cuerpo = {"nombre": "Est", "email": f"e.{uuid.uuid4()}@fiuner.edu.ar", "password": CLAVE}
    creado = run(pedir("POST", "/identidad/autoregistro/estudiante", json=cuerpo))
    assert creado.status_code == 201, creado.text
    id_ = creado.json()["id"]
    return id_, headers_de(uuid.UUID(id_), TipoPerfil.ESTUDIANTE)


def _nuevo_estudiante(ctx) -> None:
    ctx["id"], ctx["headers"] = _estudiante()


def _anotar(headers: dict[str, str], comision: str) -> None:
    respuesta = run(pedir("POST", INSCRIPCIONES, headers, json={"comision_id": comision}))
    assert respuesta.status_code == 201, respuesta.text


def _anotado_en_nueva(ctx, horario: str = "lu 10-12") -> str:
    comision = _nueva(horario)
    _anotar(ctx["headers"], comision)
    return comision


def _foto(ctx) -> list[Any]:
    """Las inscripciones del estudiante, tal como están guardadas."""
    if "id" not in ctx:
        return []
    return run(
        _sql(
            "SELECT comision_id, estado, inscripta_en, baja_en FROM inscripcion "
            "WHERE estudiante_id = CAST(:id AS uuid) ORDER BY comision_id",
            id=ctx["id"],
        )
    )


def _dejar(ctx, comision: str | None = None) -> None:
    ctx["antes"] = _foto(ctx)
    comision = comision or ctx.get("comision") or str(uuid.uuid4())
    ctx["respuesta"] = run(pedir("DELETE", f"{INSCRIPCIONES}/{comision}", ctx["headers"]))


def _cambiar(ctx, comision: str | None = None) -> None:
    ctx["antes"] = _foto(ctx)
    comision = comision or ctx.get("destino") or str(uuid.uuid4())
    ctx["respuesta"] = run(pedir("POST", CAMBIO, ctx["headers"], json={"comision_id": comision}))


def _consultar(ctx) -> dict:
    respuesta = run(pedir("GET", COMISIONES, ctx["headers"]))
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def _inscripciones(ctx, donde: str = "TRUE") -> int:
    return run(
        contar("inscripcion", f"estudiante_id = CAST(:id AS uuid) AND {donde}", id=ctx["id"])
    )


def _activas(ctx) -> list[str]:
    return [str(f[0]) for f in _foto(ctx) if f[1] == "activa"]


def _estado_en(ctx, comision: str) -> str:
    return next(f[1] for f in _foto(ctx) if str(f[0]) == comision)


def _en_aula(ctx) -> None:
    """El primer estudiante de un aula con preguntas, y otra comisión abierta de su materia."""
    aula = run(evaluaciones.preparar_aula())
    ctx["aula"] = aula
    ctx["id"], ctx["headers"] = aula.estudiantes[0]
    ctx["comision"] = aula.comision_id
    ctx["destino"] = _nueva("martes", aula.materia_id)


def _empezar(ctx, titulo: str = "Parcial 1") -> None:
    actividad = run(evaluaciones.crear_actividad(ctx["aula"], 2, titulo))
    ctx["evaluacion"] = run(evaluaciones.iniciar(ctx["headers"], actividad))
    ctx["actividad"] = actividad


def _terminar(ctx) -> None:
    run(evaluaciones.responder(ctx["headers"], ctx["evaluacion"], 0, True))
    run(evaluaciones.finalizar(ctx["headers"], ctx["evaluacion"]["id"]))


def _mis_actividades(ctx, materia: str) -> list[dict]:
    respuesta = run(
        pedir("GET", "/actividades/mis-actividades", ctx["headers"], params={"materia_id": materia})
    )
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


# --- A. Dejar la materia ---


@given("un estudiante anotado en una comisión abierta, con una actividad abierta")
def anotado_con_actividad(ctx):
    _en_aula(ctx)
    ctx["actividad"] = run(crear_actividad(ctx["aula"]))
    assert ctx["actividad"] in str(_mis_actividades(ctx, ctx["aula"].materia_id))


@when("deja la materia")
def deja(ctx):
    _dejar(ctx)
    assert ctx["respuesta"].status_code == 204, ctx["respuesta"].text


@then("su inscripción queda dada de baja, con la fecha y con él como autor")
def baja_con_autor(ctx):
    assert (
        _inscripciones(
            ctx, "estado = 'de_baja' AND baja_en IS NOT NULL AND baja_por = estudiante_id"
        )
        == 1
    )


@then("ya no la ve entre las que cursa")
def ya_no_cursa(ctx):
    assert _consultar(ctx)["cursando"] == []


@then("ya no ve esa actividad")
def ya_no_ve_la_actividad(ctx):
    respuesta = run(
        pedir(
            "GET",
            "/actividades/mis-actividades",
            ctx["headers"],
            params={"materia_id": ctx["aula"].materia_id},
        )
    )
    assert ctx["actividad"] not in respuesta.text


@then("la comisión se le vuelve a ofrecer")
def se_vuelve_a_ofrecer(ctx):
    assert ctx["comision"] in [c["id"] for c in _consultar(ctx)["abiertas"]]


@given("un estudiante que terminó una evaluación en la comisión que cursa")
@given("un estudiante que empezó y terminó una evaluación en la comisión que cursa")
def termino_una(ctx):
    _en_aula(ctx)
    _empezar(ctx)
    _terminar(ctx)
    ctx["eventos"] = _eventos_de_la_evaluacion(ctx)


def _eventos_de_la_evaluacion(ctx) -> list[Any]:
    return run(
        _sql(
            "SELECT event_type, payload FROM events WHERE aggregate_id = CAST(:id AS uuid) "
            "ORDER BY sequence_number",
            id=ctx["evaluacion"]["id"],
        )
    )


@then("su evaluación sigue guardada, con sus respuestas")
def sigue_guardada(ctx):
    assert len(ctx["eventos"]) >= 3
    assert _eventos_de_la_evaluacion(ctx) == ctx["eventos"]


@given("un estudiante que cursa dos materias")
def cursa_dos(ctx):
    aula = run(evaluaciones.preparar_aula())
    ctx["aula"] = aula
    ctx["id"], ctx["headers"] = aula.estudiantes[0]
    ctx["primera"] = aula.comision_id
    ctx["segunda"] = _anotado_en_nueva(ctx)
    ctx["comision"] = ctx["primera"]


@when("deja una de ellas")
def deja_una(ctx):
    _dejar(ctx, ctx["primera"])
    assert ctx["respuesta"].status_code == 204, ctx["respuesta"].text


@then("sigue cursando la otra")
def sigue_la_otra(ctx):
    assert [c["id"] for c in _consultar(ctx)["cursando"]] == [ctx["segunda"]]


@given(
    parsers.re(
        r"un estudiante (?P<situacion>que no está .*|que ya había .*|anotado en una comisión que se cerró)"
    )
)
def no_se_puede_dejar(ctx, situacion):
    _nuevo_estudiante(ctx)
    if situacion.startswith("que no está"):
        ctx["comision"] = _nueva()
        return
    ctx["comision"] = _anotado_en_nueva(ctx)
    if situacion.startswith("que ya había"):
        _dejar(ctx)
        assert ctx["respuesta"].status_code == 204, ctx["respuesta"].text
    else:
        _cerrar(ctx["comision"])


@when("intenta dejar esa comisión")
def intenta_dejar_esa(ctx):
    _dejar(ctx)


@then("se rechaza")
def se_rechaza(ctx):
    assert ctx["respuesta"].status_code in (409, 422), ctx["respuesta"].text


@then("sus inscripciones quedan como estaban")
def como_estaban(ctx):
    assert _foto(ctx) == ctx["antes"]


@given("un estudiante sin inscripciones")
def sin_inscripciones(ctx):
    _nuevo_estudiante(ctx)


@when("intenta dejar una comisión que no existe")
def dejar_inexistente(ctx):
    _dejar(ctx, str(uuid.uuid4()))


@then("recibe que la comisión no existe")
def no_existe(ctx):
    assert ctx["respuesta"].status_code == 404, ctx["respuesta"].text


# --- B. Cambiar de comisión ---


@given("un estudiante anotado en la comisión de los lunes de una materia")
def anotado_los_lunes(ctx):
    _nuevo_estudiante(ctx)
    ctx["materia"] = run(_materia())
    ctx["lunes"] = _nueva("lunes", ctx["materia"])
    _anotar(ctx["headers"], ctx["lunes"])


@given("otra comisión abierta de esa materia, los martes")
def otra_los_martes(ctx):
    ctx["martes"] = _nueva("martes", ctx["materia"])


@when("se cambia a la de los martes")
def cambia_a_martes(ctx):
    _cambiar(ctx, ctx["martes"])
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text


@then("queda con inscripción activa solo en la de los martes")
def solo_martes(ctx):
    assert _activas(ctx) == [ctx["martes"]]


@then("su inscripción en la de los lunes queda dada de baja")
def lunes_de_baja(ctx):
    assert _estado_en(ctx, ctx["lunes"]) == "de_baja"


@given("un estudiante que se cambió de la comisión de los lunes a la de los martes")
def ya_se_cambio(ctx):
    anotado_los_lunes(ctx)
    otra_los_martes(ctx)
    cambia_a_martes(ctx)


@when("se cambia otra vez a la de los lunes")
def vuelve_a_lunes(ctx):
    _cambiar(ctx, ctx["lunes"])
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text


@then("se reactiva su inscripción en la de los lunes, sin crear otra")
def lunes_reactivada(ctx):
    assert _estado_en(ctx, ctx["lunes"]) == "activa"
    assert _inscripciones(ctx) == 2


@then("su inscripción en la de los martes queda dada de baja")
def martes_de_baja(ctx):
    assert _estado_en(ctx, ctx["martes"]) == "de_baja"


@given("una actividad abierta dirigida a las comisiones de los lunes y de los martes")
def actividad_de_las_dos(ctx):
    _en_aula(ctx)
    ctx["martes"] = ctx["destino"]
    run(asignar_docente_a_comision_existente(ctx["martes"], ctx["aula"].docente))
    ctx["actividad"] = run(
        crear_actividad(ctx["aula"], comisiones=[ctx["comision"], ctx["martes"]])
    )


@given("un estudiante de la comisión de los lunes que ya la terminó")
def ya_la_termino(ctx):
    ctx["evaluacion"] = run(evaluaciones.iniciar(ctx["headers"], ctx["actividad"]))
    _terminar(ctx)


@then("ve esa actividad como finalizada")
def la_ve_finalizada(ctx):
    mias = _mis_actividades(ctx, ctx["aula"].materia_id)
    propia = next(a for a in mias if ctx["actividad"] in a.values())
    assert "inalizada" in str(propia), propia


@then("si la inicia recibe su misma evaluación, no una nueva")
def misma_evaluacion(ctx):
    respuesta = run(
        pedir("POST", "/evaluaciones", ctx["headers"], json={"actividad_id": ctx["actividad"]})
    )
    if respuesta.status_code == 200:
        assert respuesta.json()["id"] == ctx["evaluacion"]["id"]
    else:
        assert respuesta.status_code in (409, 422), respuesta.text
    iniciadas = run(
        contar(
            "events",
            "event_type = 'EvaluacionIniciada' AND payload->>'actividad_id' = :a",
            a=ctx["actividad"],
        )
    )
    assert iniciadas == 1


@given("un estudiante anotado en una comisión abierta")
def anotado_en_una(ctx):
    _nuevo_estudiante(ctx)
    ctx["comision"] = _anotado_en_nueva(ctx)


@when("intenta cambiarse a esa misma comisión")
def cambiar_a_la_misma(ctx):
    _cambiar(ctx, ctx["comision"])


@then("se rechaza porque ya cursa la materia")
def rechazo_ya_cursa(ctx):
    assert ctx["respuesta"].status_code == 409, ctx["respuesta"].text
    assert "ya_cursa_la_materia" in ctx["respuesta"].text or "ya cursa" in ctx["respuesta"].text


@given("una comisión ofrecida")
def ofrecida(ctx):
    ctx["destino"] = _nueva()


@when("intenta cambiarse a esa comisión")
def cambiar_a_esa(ctx):
    _cambiar(ctx)


@then("se rechaza como regla incumplida")
def regla_incumplida(ctx):
    assert ctx["respuesta"].status_code == 422, ctx["respuesta"].text


@then("no se crea ninguna inscripción")
def ninguna(ctx):
    assert _inscripciones(ctx) == 0


@given(
    parsers.re(
        r"otra comisión de esa materia (?P<situacion>cerrada|dada de baja|sin ningún docente asignado)"
    )
)
def otra_no_ofrecida(ctx, situacion):
    if situacion == "sin ningún docente asignado":
        ctx["destino"] = _nueva("martes", ctx["materia"], docente=None)
        return
    ctx["destino"] = _nueva("martes", ctx["materia"])
    if situacion == "cerrada":
        _cerrar(ctx["destino"])
    else:
        _deshabilitar("comision", ctx["destino"])


@when("intenta cambiarse a esa otra comisión")
def cambiar_a_la_otra(ctx):
    _cambiar(ctx)


@then("sigue anotado en la de los lunes")
def sigue_en_lunes(ctx):
    assert _activas(ctx) == [ctx["lunes"]]


@given("un estudiante anotado en una comisión de una materia que se dio de baja")
def anotado_en_materia_de_baja(ctx):
    _nuevo_estudiante(ctx)
    ctx["comision"] = _anotado_en_nueva(ctx)
    ctx["materia"] = _materia_de(ctx["comision"])


@given("otra comisión abierta de esa materia")
def otra_abierta(ctx):
    ctx["destino"] = _nueva("martes", ctx["materia"])
    _deshabilitar("materia", ctx["materia"])


@then("sigue anotado en la suya")
def sigue_en_la_suya(ctx):
    assert _activas(ctx) == [ctx["comision"]]


@when("intenta cambiarse a una comisión que no existe")
def cambiar_a_inexistente(ctx):
    _cambiar(ctx, str(uuid.uuid4()))


@given("un estudiante anotado en una comisión, con otras dos abiertas de esa materia")
def con_otras_dos(ctx):
    anotado_los_lunes(ctx)
    ctx["dos"] = [_nueva("martes", ctx["materia"]), _nueva("miércoles", ctx["materia"])]


@when("pide cambiarse a las dos al mismo tiempo")
def cambios_a_la_vez(ctx):
    async def juntos():
        return await asyncio.gather(
            *(pedir("POST", CAMBIO, ctx["headers"], json={"comision_id": c}) for c in ctx["dos"])
        )

    ctx["respuestas"] = run(juntos())


@then("queda con una sola inscripción activa en esa materia")
def una_activa(ctx):
    assert all(r.status_code < 500 for r in ctx["respuestas"])
    assert len(_activas(ctx)) == 1


# --- C. Evaluación a medias ---


@given(
    parsers.parse(
        'un estudiante que empezó la evaluación "{titulo}" en la comisión que cursa y la tiene {estado}'
    )
)
def a_medias(ctx, titulo, estado):
    _en_aula(ctx)
    _empezar(ctx, titulo)
    if estado == "suspendida":
        respuesta = run(
            pedir("POST", f"/evaluaciones/{ctx['evaluacion']['id']}/suspender", ctx["headers"])
        )
        assert respuesta.status_code == 200, respuesta.text
    else:
        assert estado == "en curso"


@when(parsers.re(r"intenta (?P<accion>dejar la materia|cambiar de comisión)"))
def intenta(ctx, accion):
    if accion == "dejar la materia":
        _dejar(ctx)
    else:
        _cambiar(ctx)


@then(parsers.parse('se rechaza porque tiene sin terminar "{titulo}"'))
def rechazo_sin_terminar(ctx, titulo):
    assert ctx["respuesta"].status_code == 409, ctx["respuesta"].text
    detalle = ctx["respuesta"].json()["detail"]
    assert detalle["codigo"] == "tiene_evaluacion_sin_terminar"
    assert detalle["actividades"] == [titulo]


@then("se acepta")
def se_acepta(ctx):
    assert ctx["respuesta"].status_code in (200, 204), ctx["respuesta"].text


@given("tiene una evaluación sin terminar en la primera")
def sin_terminar_en_la_primera(ctx):
    _empezar(ctx)


@when("deja la segunda")
def deja_la_segunda(ctx):
    _dejar(ctx, ctx["segunda"])


# --- D. Cursadas anteriores ---


@given("un estudiante que dejó una comisión")
def dejo_una(ctx):
    _nuevo_estudiante(ctx)
    ctx["materia"] = run(_materia("Ingeniería de Software"))
    ctx["comision"] = run(_comision(ctx["materia"], "lunes", "Ana Ruiz"))
    _anotar(ctx["headers"], ctx["comision"])
    _dejar(ctx)
    assert ctx["respuesta"].status_code == 204, ctx["respuesta"].text


@when("consulta sus comisiones")
def consulta(ctx):
    ctx["listado"] = _consultar(ctx)


@then(
    parsers.parse(
        'esa comisión aparece entre las anteriores como "{motivo}", con su materia, horario, '
        "docente y la fecha en que la dejó"
    )
)
def anterior_con_datos(ctx, motivo):
    (anterior,) = ctx["listado"]["anteriores"]
    fecha = datetime.fromisoformat(anterior.pop("fecha"))
    assert abs((datetime.now(UTC) - fecha).total_seconds()) < 120
    assert anterior == {
        "id": ctx["comision"],
        "materia_id": ctx["materia"],
        "materia": "Ingeniería de Software",
        "horario": "lunes",
        "docentes": ["Ana Ruiz"],
        "motivo": motivo,
    }


@given("un estudiante anotado en una comisión que después se cerró")
def anotado_y_cerrada(ctx):
    anotado_en_una(ctx)
    _cerrar(ctx["comision"])


@then(
    parsers.parse(
        'esa comisión aparece entre las anteriores como "{motivo}", con la fecha de cierre'
    )
)
def anterior_con_cierre(ctx, motivo):
    (anterior,) = ctx["listado"]["anteriores"]
    assert (anterior["id"], anterior["motivo"]) == (ctx["comision"], motivo)
    assert anterior["fecha"] is not None


@then("no aparece entre las que cursa")
def no_cursa(ctx):
    assert ctx["listado"]["cursando"] == []


@given("un estudiante anotado en una comisión que después se dio de baja")
def anotado_y_deshabilitada(ctx):
    anotado_en_una(ctx)
    _deshabilitar("comision", ctx["comision"])


@then(parsers.parse('esa comisión aparece entre las anteriores como "{motivo}", sin fecha'))
def anterior_sin_fecha(ctx, motivo):
    (anterior,) = ctx["listado"]["anteriores"]
    assert (anterior["id"], anterior["motivo"], anterior["fecha"]) == (
        ctx["comision"],
        motivo,
        None,
    )


@given("un estudiante que dejó una comisión que después se cerró")
def dejo_y_se_cerro(ctx):
    dejo_una(ctx)
    _cerrar(ctx["comision"])


@then(parsers.re(r'esa comisión aparece entre las anteriores como "(?P<motivo>[^"]+)"$'))
def anterior_solo_motivo(ctx, motivo):
    assert [(a["id"], a["motivo"]) for a in ctx["listado"]["anteriores"]] == [
        (ctx["comision"], motivo)
    ]


@given("un estudiante que dejó dos materias en fechas distintas")
def dejo_dos(ctx):
    _nuevo_estudiante(ctx)
    ctx["vieja"] = _anotado_en_nueva(ctx, "a")
    ctx["reciente"] = _anotado_en_nueva(ctx, "z")
    for comision in (ctx["vieja"], ctx["reciente"]):
        _dejar(ctx, comision)
        assert ctx["respuesta"].status_code == 204, ctx["respuesta"].text
    run(
        _sql(
            "UPDATE inscripcion SET baja_en = baja_en - interval '30 days' "
            "WHERE comision_id = CAST(:id AS uuid)",
            id=ctx["vieja"],
        )
    )


@then("recibe primero la que dejó más recientemente")
def mas_reciente_primero(ctx):
    assert [a["id"] for a in ctx["listado"]["anteriores"]] == [ctx["reciente"], ctx["vieja"]]


# --- Permisos ---


@given("dos estudiantes anotados en la misma comisión")
def dos_en_la_misma(ctx):
    anotado_en_una(ctx)
    _, ctx["otro"] = _estudiante()
    _anotar(ctx["otro"], ctx["comision"])


@when("el primero deja la materia")
def deja_el_primero(ctx):
    _dejar(ctx)
    assert ctx["respuesta"].status_code == 204, ctx["respuesta"].text


@then("el segundo sigue cursándola")
def segundo_sigue(ctx):
    respuesta = run(pedir("GET", COMISIONES, ctx["otro"]))
    assert [c["id"] for c in respuesta.json()["cursando"]] == [ctx["comision"]]


@given(parsers.re(r"(?P<quien>un docente|un administrador|alguien sin sesión)"))
def quien_pide(ctx, quien):
    roles = {"un docente": TipoPerfil.DOCENTE, "un administrador": TipoPerfil.ADMINISTRADOR}
    ctx["headers"] = headers_de(uuid.uuid4(), roles[quien]) if quien in roles else {}


@then(parsers.parse("recibe {codigo:d}"))
def recibe(ctx, codigo):
    assert ctx["respuesta"].status_code == codigo, ctx["respuesta"].text
