"""Steps BDD de `US-14.2.1`: evaluar una entrega desde el celular."""

from __future__ import annotations

import asyncio
import json
import uuid
from collections.abc import Iterator
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from sqlalchemy import text

from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.inc6._helpers import headers_de
from tests.integration.trabajos_practicos._api import Aula, ejecutar, limpiar, pedir, valor

pytestmark = pytest.mark.historia("US-14.2.1")

scenarios("../../features/trabajos_practicos/US-14.2.1-evaluar-una-entrega.feature")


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


def _evaluar(ctx, metodo, ruta="", cuerpo=None, **opciones):
    ctx["respuesta"] = run(ctx["aula"].evaluar(metodo, ruta, cuerpo, **opciones))
    return ctx["respuesta"]


def _mia(ctx):
    respuesta = run(ctx["aula"].evaluar("GET"))
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def _valores(evaluacion):
    return {c["texto"]: c["valor"] for c in evaluacion["criterios"]}


# --- Marcar y confirmar ---


@given(parsers.parse('marqué "{criterio}" como "{valor}"'))
@when(parsers.parse('marco "{criterio}" como "{valor}"'))
def marco(ctx, criterio, valor):
    aula = ctx["aula"]
    _evaluar(ctx, "PUT", f"/criterios/{aula.criterios[criterio]}", {"valor": valor})


@when(parsers.parse('anoto "{texto}"'))
def anoto(ctx, texto):
    assert _evaluar(ctx, "PUT", "/observacion", {"texto": texto}).status_code == 200


@when("confirmo mi evaluación")
def confirmo(ctx):
    _evaluar(ctx, "POST", "/confirmacion")


@given("marqué todos los criterios")
def marque_todo(ctx):
    run(ctx["aula"].marcar_todo("alcanzado"))


@given("confirmé mi evaluación")
@given('confirmé mi evaluación con todo en "alcanzado"')
def confirme(ctx):
    marque_todo(ctx)
    confirmo(ctx)
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text


@given(parsers.parse('Laura confirmó su evaluación con la observación "{texto}"'))
def confirmo_laura(ctx, texto):
    aula = ctx["aula"]

    async def evaluar():
        await aula.marcar_todo("superado", quien=aula.laura)
        await aula.evaluar("PUT", "/observacion", {"texto": texto}, quien=aula.laura)
        return await aula.evaluar("POST", "/confirmacion", quien=aula.laura)

    assert run(evaluar()).status_code == 200
    ctx["secreto"] = texto


@when("Laura y yo marcamos todos los criterios a la vez")
def a_la_vez(ctx):
    aula = ctx["aula"]

    async def marcar():
        return await asyncio.gather(
            *(
                aula.evaluar("PUT", f"/criterios/{criterio}", {"valor": con}, quien=quien)
                for criterio in aula.criterios.values()
                for quien, con in ((aula.yo, "alcanzado"), (aula.laura, "superado"))
            )
        )

    assert [r.status_code for r in run(marcar())] == [200] * 4


@then("quedan guardados los valores de los dos")
def de_los_dos(ctx):
    aula = ctx["aula"]
    assert set(_valores(_mia(ctx)).values()) == {"alcanzado"}
    suya = run(aula.evaluar("GET", quien=aula.laura)).json()
    assert set(_valores(suya).values()) == {"superado"}


@then(
    parsers.re(
        r'al volver, "(?P<criterio>.+)" sigue en "(?P<valor>.+)" y la observación es "(?P<obs>.*)"'
    )
)
def al_volver(ctx, criterio, valor, obs):
    mia = _mia(ctx)
    assert _valores(mia)[criterio] == valor
    assert mia["observacion"] == obs


@then(parsers.parse('"{criterio}" sigue sin marcar'))
def sin_marcar(ctx, criterio):
    assert _valores(_mia(ctx))[criterio] is None


@then("mi evaluación no tiene criterios marcados")
def nada_marcado(ctx):
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text
    assert set(_valores(_mia(ctx)).values()) == {None}


# --- Rechazos ---


@then(parsers.parse('recibo un {codigo:d} "{clave:w}"'))
def recibo(ctx, codigo, clave):
    respuesta = ctx["respuesta"]
    assert respuesta.status_code == codigo, respuesta.text
    assert respuesta.json()["detail"]["codigo"] == clave


@then(parsers.parse('recibo un 422 "criterios_sin_marcar" que dice que falta "{criterio}"'))
def recibo_sin_marcar(ctx, criterio):
    recibo(ctx, 422, "criterios_sin_marcar")
    assert ctx["respuesta"].json()["detail"]["criterios"] == [ctx["aula"].criterios[criterio]]
    assert not _mia(ctx)["confirmada"]


@then(parsers.parse("la operación se rechaza con {codigo:d}"))
def se_rechaza(ctx, codigo):
    assert ctx["respuesta"].status_code == codigo, ctx["respuesta"].text


@when("intento marcar al Grupo 2")
def marcar_al_ajeno(ctx):
    aula = ctx["aula"]
    criterio = aula.criterios["Cohesión"]
    _evaluar(ctx, "PUT", f"/criterios/{criterio}", {"valor": "alcanzado"}, grupo=aula.ajeno)


@when("un estudiante intenta cada operación")
def un_estudiante(ctx):
    aula = ctx["aula"]
    estudiante = headers_de(uuid.UUID(aula.ana), TipoPerfil.ESTUDIANTE)
    criterio = aula.criterios["Cohesión"]

    async def intentar():
        return [
            await aula.evaluar("GET", quien=estudiante),
            await aula.evaluar(
                "PUT", f"/criterios/{criterio}", {"valor": "alcanzado"}, quien=estudiante
            ),
            await aula.evaluar("PUT", "/observacion", {"texto": "x"}, quien=estudiante),
            await aula.evaluar("POST", "/confirmacion", quien=estudiante),
            await pedir("GET", aula.ruta_tablero, estudiante),
        ]

    ctx["respuestas"] = run(intentar())


@then("todas se rechazan con 403")
def todas_403(ctx):
    assert [r.status_code for r in ctx["respuestas"]] == [403] * 5


@given("la entrega está anulada en mi comisión")
def anulada(ctx):
    aula = ctx["aula"]
    ruta = f"/{aula.trabajo['id']}/aplicaciones/{aula.comision}/anulaciones"
    respuesta = run(aula.catedra.pedir("POST", ruta, entrega_id=aula.entrega))
    assert respuesta.status_code < 300, respuesta.text


@given("mi comisión está cerrada")
def cerrada(ctx):
    run(ejecutar("UPDATE comision SET cerrada = true"))


@when("intento armar un grupo nuevo")
def armar_otro(ctx):
    aula = ctx["aula"]
    cuerpo = {"estudiantes_ids": [aula.carla]}
    ctx["respuesta"] = run(pedir("POST", aula.ruta_grupos, aula.yo, json=cuerpo))


# --- La rúbrica ---


@given("alguien cambió la rúbrica mientras yo evaluaba")
@when("edito la rúbrica de la entrega")
def edito_la_rubrica(ctx):
    ctx["respuesta"] = run(ctx["aula"].editar_rubrica())


@when("confirmo y Laura edita la rúbrica a la vez")
def confirmo_y_edita(ctx):
    aula = ctx["aula"]

    async def a_la_vez():
        return await asyncio.gather(aula.evaluar("POST", "/confirmacion"), aula.editar_rubrica())

    ctx["respuestas"] = run(a_la_vez())


@then("uno gana y el otro recibe el error que corresponde")
def uno_gana(ctx):
    confirmar, editar = ctx["respuestas"]
    if confirmar.status_code == 200:
        assert editar.status_code == 409
        assert editar.json()["detail"]["codigo"] == "rubrica_fija"
    else:
        assert (confirmar.status_code, editar.status_code) == (422, 200)
        assert confirmar.json()["detail"]["codigo"] == "criterios_sin_marcar"


# --- Qué se ve, historial y tablero ---


@when("consulto la evaluación, el tablero y los grupos")
def consulto_todo(ctx):
    aula = ctx["aula"]

    async def consultar():
        return [
            await aula.evaluar("GET"),
            await pedir("GET", aula.ruta_tablero, aula.yo),
            await pedir("GET", aula.ruta_grupos, aula.yo),
        ]

    ctx["respuestas"] = run(consultar())
    assert [r.status_code for r in ctx["respuestas"]] == [200] * 3


@then("figura que Laura confirmó")
def laura_confirmo(ctx):
    mia, tablero, _ = (r.json() for r in ctx["respuestas"])
    assert [(d["nombre"], d["confirmo"]) for d in mia["otros_docentes"]] == [("Laura", True)]
    docentes = {d["nombre"]: d["confirmo"] for d in tablero["grupos"][0]["docentes"]}
    assert docentes["Laura"] and sum(docentes.values()) == 1


@then("ninguna respuesta trae sus valores, su observación ni su nota")
def sin_lo_de_laura(ctx):
    todo = json.dumps([r.json() for r in ctx["respuestas"]], ensure_ascii=False)
    for prohibido in ("superado", ctx["secreto"]):
        assert prohibido not in todo
    assert {g["nota"] for g in ctx["respuestas"][1].json()["grupos"]} == {None}


HISTORIAL = (
    "SELECT hecho, anterior, nuevo, docente_id, criterio_id, en"
    " FROM trabajo_practico_evaluacion_historial ORDER BY id"
)


async def _historial():
    async with unidad_de_trabajo() as session:
        return (await session.execute(text(HISTORIAL))).all()


@then(parsers.parse('el historial dice que pasó de "{antes}" a "{despues}", quién y cuándo'))
def historial(ctx, antes, despues):
    aula = ctx["aula"]
    confirmacion, correccion = run(_historial())
    assert confirmacion.hecho == "evaluacion_confirmada"
    assert (correccion.hecho, correccion.anterior, correccion.nuevo) == (
        "criterio_corregido",
        antes,
        despues,
    )
    assert correccion.docente_id == aula.catedra.docente_id
    assert str(correccion.criterio_id) == aula.criterios["Cohesión"]
    assert correccion.en >= confirmacion.en


@then("el historial de la entrega está vacío")
def historial_vacio(ctx):
    assert run(valor("SELECT count(*) FROM trabajo_practico_evaluacion_historial")) == 0


def _en_el_tablero(ctx, nombre):
    respuesta = run(pedir("GET", ctx["aula"].ruta_tablero, ctx["aula"].yo))
    assert respuesta.status_code == 200, respuesta.text
    return next(g for g in respuesta.json()["grupos"] if g["nombre"] == nombre)


@then(parsers.parse('en el tablero el "{nombre}" me toca y está "{estado}"'))
def me_toca(ctx, nombre, estado):
    grupo = _en_el_tablero(ctx, nombre)
    assert (grupo["me_toca"], grupo["estado"]) == (True, estado)


@then(parsers.parse('el "{nombre}" no me toca y está "{estado}"'))
def no_me_toca(ctx, nombre, estado):
    grupo = _en_el_tablero(ctx, nombre)
    assert (grupo["me_toca"], grupo["estado"]) == (False, estado)
