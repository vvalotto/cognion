"""Steps BDD de `US-14.2.2`: calcular, cerrar y reabrir la nota de una entrega."""

from __future__ import annotations

import asyncio
import uuid
from collections.abc import Iterator
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import unidad_de_trabajo
from src.trabajos_practicos.entities.notas import evaluacion_que_cuenta
from src.trabajos_practicos.frameworks.repositories.evaluacion_repository import (
    SQLAlchemyEvaluacionRepository,
)
from tests.integration.inc6._helpers import headers_de
from tests.integration.trabajos_practicos._api import Aula, ejecutar, limpiar, pedir

pytestmark = pytest.mark.historia("US-14.2.2")

scenarios("../../features/trabajos_practicos/US-14.2.2-cerrar-una-entrega.feature")


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture
def ctx() -> Iterator[dict[str, Any]]:
    """Estado del escenario, con la base vacía antes y después."""
    run(limpiar())
    yield {}
    run(limpiar())


@given("el Grupo 1, que evaluamos Laura y yo, y el Grupo 2, que evalúa solo Laura")
def grupos(ctx):
    ctx["aula"] = run(Aula.crear())


@given(parsers.parse('una entrega con los criterios "{uno}" y "{dos}"'))
def entrega(ctx, uno, dos):
    assert list(ctx["aula"].criterios) == [uno, dos]


# --- Evaluar ---


@given(parsers.parse('confirmé con "{valores}"'))
def confirme(ctx, valores):
    run(ctx["aula"].confirmar_con(*valores.split(", ")))


@given(parsers.parse('Laura confirmó con "{valores}"'))
def confirmo_laura(ctx, valores):
    run(ctx["aula"].confirmar_con(*valores.split(", "), quien=ctx["aula"].laura))


def _marcar(ctx, criterio, valor, quien=None):
    aula = ctx["aula"]
    ruta = f"/criterios/{aula.criterios[criterio]}"
    assert run(aula.evaluar("PUT", ruta, {"valor": valor}, quien=quien)).status_code == 200


@when(parsers.parse('marco "{criterio}" como "{valor}"'))
def marco(ctx, criterio, valor):
    _marcar(ctx, criterio, valor)


@when(parsers.parse('Laura corrige "{criterio}" a "{valor}"'))
def corrige_laura(ctx, criterio, valor):
    _marcar(ctx, criterio, valor, ctx["aula"].laura)


# --- Revisar ---


def _revision(ctx, **opciones):
    respuesta = run(ctx["aula"].revisar(**opciones))
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


@when("reviso al Grupo 1")
def reviso(ctx):
    ctx["revision"] = _revision(ctx)


@when("reviso al Grupo 2")
def reviso_ajeno(ctx):
    ctx["revision"] = _revision(ctx, grupo=ctx["aula"].ajeno)


@then(parsers.parse('la nota es "{nota}" y el nivel es "{nivel}"'))
def la_nota(ctx, nota, nivel):
    assert ctx["revision"]["notas"]["nota"] == {"valor": nota, "nivel": nivel}


@then(parsers.parse('falta confirmar "{nombre}"'))
def falta(ctx, nombre):
    assert [d["nombre"] for d in ctx["revision"]["docentes"] if not d["confirmo"]] == [nombre]


@then("no veo ninguna nota, pero sí que Laura confirmó")
def sin_notas(ctx):
    revision = ctx["revision"]
    assert revision["notas"] is None
    assert {d["nombre"]: d["confirmo"] for d in revision["docentes"]}["Laura"]
    assert "superado" not in str(revision)


@then(parsers.parse('veo la nota "{nota}" aunque no lo evalúo'))
def veo_la_ajena(ctx, nota):
    revision = ctx["revision"]
    assert not revision["me_toca"]
    assert revision["notas"]["nota"]["valor"] == nota


# --- Cerrar y reabrir ---


@given(parsers.parse('cerré con la nota "{nota}"'))
@when(parsers.parse('cierro con la nota "{nota}"'))
def cierro(ctx, nota):
    ctx["respuesta"] = run(ctx["aula"].cerrar(nota))


@when("reabro la entrega")
def reabro(ctx):
    ctx["respuesta"] = run(ctx["aula"].reabrir())


@when("Laura reabre la entrega")
def reabre_laura(ctx):
    respuesta = run(ctx["aula"].reabrir(quien=ctx["aula"].laura))
    assert (respuesta.status_code, respuesta.json()["estado"]) == (200, "reabierta")


@given("Laura confirmó y cerró al Grupo 2")
def cerro_laura(ctx):
    _cerrar_el_dos(ctx, "alcanzado", "7.00")


def _cerrar_el_dos(ctx, valor, nota):
    aula = ctx["aula"]
    run(aula.confirmar_con(valor, quien=aula.laura, grupo=aula.ajeno))
    respuesta = run(aula.cerrar(nota, quien=aula.laura, grupo=aula.ajeno))
    assert respuesta.status_code == 200, respuesta.text


@then(parsers.parse('la entrega está "{estado}", la cerré yo y la nota es "{nota}"'))
def quedo(ctx, estado, nota):
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text
    visto = ctx["respuesta"].json()
    assert (visto["estado"], visto["cerrada_por"]) == (estado, "docente")
    assert visto["notas"]["nota"]["valor"] == nota
    assert visto == _revision(ctx)


@then(parsers.parse('la entrega está en curso y la nota es "{nota}"'))
def sigue_en_curso(ctx, nota):
    visto = _revision(ctx)
    assert (visto["estado"], visto["notas"]["nota"]["valor"]) == ("en_curso", nota)


@then(parsers.parse('recibo un {codigo:d} "{clave:w}"'))
def recibo(ctx, codigo, clave):
    respuesta = ctx["respuesta"]
    assert respuesta.status_code == codigo, respuesta.text
    assert respuesta.json()["detail"]["codigo"] == clave


@when(parsers.parse('Laura y yo cerramos a la vez con la nota "{nota}"'))
def cerramos(ctx, nota):
    aula = ctx["aula"]

    async def a_la_vez():
        return await asyncio.gather(aula.cerrar(nota), aula.cerrar(nota, quien=aula.laura))

    ctx["respuestas"] = run(a_la_vez())


@then("uno cierra y el otro recibe un 409")
def uno_cierra(ctx):
    assert sorted(r.status_code for r in ctx["respuestas"]) == [200, 409]


@then("el historial tiene un solo cierre")
def un_cierre(ctx):
    hechos = [r["hecho"] for r in _revision(ctx)["notas"]["historial"]]
    assert hechos.count("entrega_cerrada") == 1


@when("intento marcar, anotar, confirmar y cambiar los docentes de la entrega")
def intento_todo(ctx):
    aula = ctx["aula"]
    docentes = f"/grupos/{aula.grupo}/entregas/{aula.entrega}/docentes"
    criterio = f"/criterios/{aula.criterios['Cohesión']}"

    async def intentar():
        return [
            await aula.evaluar("PUT", criterio, {"valor": "superado"}),
            await aula.evaluar("PUT", "/observacion", {"texto": "Otra"}),
            await aula.evaluar("POST", "/confirmacion"),
            await pedir("PUT", docentes, aula.yo, json={"docentes_ids": [aula.laura_id]}),
            await pedir("DELETE", docentes, aula.yo),
        ]

    ctx["respuestas"] = run(intentar())


@then(parsers.parse('todo se rechaza con 409 "{clave}"'))
def todo_409(ctx, clave):
    for respuesta in ctx["respuestas"]:
        assert respuesta.status_code == 409, respuesta.text
        assert respuesta.json()["detail"]["codigo"] == clave


@then("el historial dice, en orden, qué hizo cada uno y con qué nota quedó")
def el_historial(ctx):
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text
    historial = _revision(ctx)["notas"]["historial"]
    assert [(r["hecho"], r["docente"], r["nota"]) for r in historial] == [
        ("evaluacion_confirmada", "docente", "7.00"),
        ("entrega_cerrada", "docente", "7.00"),
        ("entrega_reabierta", "Laura", "7.00"),
        ("criterio_corregido", "docente", "8.50"),
        ("entrega_cerrada", "docente", "8.50"),
    ]
    assert (historial[3]["criterio"], historial[3]["anterior"], historial[3]["nuevo"]) == (
        "Cohesión",
        "alcanzado",
        "superado",
    )
    assert [r["en"] for r in historial] == sorted(r["en"] for r in historial)


# --- Cambio de grupo ---


@given("Carla también integra el Grupo 1")
def sumar_a_carla(ctx):
    aula = ctx["aula"]
    ruta = f"/grupos/{aula.grupo}/integrantes"
    respuesta = run(pedir("POST", ruta, aula.yo, json={"estudiantes_ids": [aula.carla]}))
    assert respuesta.status_code == 200, respuesta.text


@when(parsers.parse('Carla pasa al Grupo 2, que Laura cierra con "{valor}"'))
def cambia_de_grupo(ctx, valor):
    aula = ctx["aula"]
    cuerpo = {"estudiante_id": aula.carla, "grupo_destino_id": aula.ajeno}
    respuesta = run(pedir("POST", f"/grupos/{aula.grupo}/cambios-de-grupo", aula.yo, json=cuerpo))
    assert respuesta.status_code == 200, respuesta.text
    _cerrar_el_dos(ctx, valor, "10.00")


@then("la nota que le cuenta a Carla es la del Grupo 1")
def la_que_cuenta(ctx):
    aula = ctx["aula"]
    grupos = [uuid.UUID(aula.ajeno), uuid.UUID(aula.grupo)]

    async def buscar():
        async with unidad_de_trabajo() as session:
            repositorio = SQLAlchemyEvaluacionRepository(session)
            todas = await repositorio.listar(grupos, uuid.UUID(aula.entrega))
            return evaluacion_que_cuenta(todas.values(), uuid.UUID(aula.carla))

    assert str(run(buscar()).grupo_id) == aula.grupo


@then(parsers.parse('la entrega del Grupo 1 sigue siendo de "{nombres}"'))
def sigue_siendo_de(ctx, nombres):
    assert [p["nombre"] for p in _revision(ctx)["integrantes"]] == nombres.split(", ")


# --- Permisos ---


@then(parsers.parse("cerrar el Grupo 2 se rechaza con {codigo:d}"))
def cerrar_ajeno(ctx, codigo):
    assert run(ctx["aula"].cerrar("7.00", grupo=ctx["aula"].ajeno)).status_code == codigo


@then(parsers.parse("cerrar con la entrega anulada se rechaza con {codigo:d}"))
def cerrar_anulada(ctx, codigo):
    run(ctx["aula"].anular())
    assert run(ctx["aula"].cerrar("7.00")).status_code == codigo


@then(parsers.parse("cerrar con la comisión cerrada se rechaza con {codigo:d}"))
def cerrar_en_cerrada(ctx, codigo):
    run(ejecutar("UPDATE comision SET cerrada = true"))
    assert run(ctx["aula"].cerrar("7.00")).status_code == codigo


@when("un estudiante intenta revisar, cerrar y reabrir")
def un_estudiante(ctx):
    aula = ctx["aula"]
    estudiante = headers_de(uuid.UUID(aula.ana), TipoPerfil.ESTUDIANTE)

    async def intentar():
        return [
            await aula.revisar(quien=estudiante),
            await aula.cerrar("7.00", quien=estudiante),
            await aula.reabrir(quien=estudiante),
        ]

    ctx["respuestas"] = run(intentar())


@then("todas se rechazan con 403")
def todas_403(ctx):
    assert [r.status_code for r in ctx["respuestas"]] == [403] * 3
