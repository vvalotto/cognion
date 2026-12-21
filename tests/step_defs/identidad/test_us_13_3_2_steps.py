"""Steps BDD de `US-13.3.2`: el administrador inscribe y da de baja, contra la API."""

from __future__ import annotations

import asyncio
import uuid
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from src.shared.entities.tipo_perfil import TipoPerfil
from tests.integration.identidad.api._apoyo_de_alta_y_baja import (
    admin_suelto,
    limpiar_todo,
    pedir,
)
from tests.integration.inc6._helpers import headers_de
from tests.step_defs.identidad import test_us_13_2_3_steps as apoyo

pytestmark = pytest.mark.historia("US-13.3.2")

scenarios("../../features/identidad/US-13.3.2-admin-inscribe.feature")

run = apoyo.run


@pytest.fixture(autouse=True)
def base_limpia():
    run(limpiar_todo())
    yield
    run(limpiar_todo())


@pytest.fixture
def ctx() -> dict[str, Any]:
    return {"admin": admin_suelto()}


def _ruta(ctx, sufijo: str) -> str:
    return f"/cuentas/{ctx['id']}/{sufijo}"


def _inscribir(ctx, comision, quien=None):
    return pedir(
        "POST", _ruta(ctx, "inscripciones"), quien or ctx["admin"], json={"comision_id": comision}
    )


def _cambiar(ctx, comision, quien=None):
    return pedir(
        "POST",
        _ruta(ctx, "inscripciones/cambio"),
        quien or ctx["admin"],
        json={"comision_id": comision},
    )


def _ver(ctx, quien=None):
    return pedir("GET", _ruta(ctx, "comisiones"), quien or ctx["admin"])


def _cursando(ctx) -> list[str]:
    respuesta = run(_ver(ctx))
    assert respuesta.status_code == 200, respuesta.text
    return [c["id"] for c in respuesta.json()["cursando"]]


def _dos_comisiones(ctx) -> None:
    ctx["materia"] = run(apoyo._materia())
    ctx["comision"] = apoyo._nueva("lu 10-12", ctx["materia"])
    ctx["otra"] = apoyo._nueva("ma 10-12", ctx["materia"])


@given("un estudiante anotado en una comisión de una materia")
def anotado(ctx):
    ctx["comision"] = apoyo._nueva("lu 10-12")
    apoyo._nuevo_estudiante(ctx)
    apoyo._anotar(ctx["headers"], ctx["comision"])


@given("un estudiante sin comisiones y una comisión abierta con docente")
def sin_comisiones(ctx):
    ctx["comision"] = apoyo._nueva()
    apoyo._nuevo_estudiante(ctx)


@given("un estudiante que rindió una actividad y dejó la comisión")
def rindio_y_dejo(ctx):
    apoyo._en_aula(ctx)
    ctx["materia"] = ctx["aula"].materia_id
    apoyo._empezar(ctx)
    apoyo._terminar(ctx)
    apoyo._dejar(ctx)
    assert ctx["respuesta"].status_code == 204, ctx["respuesta"].text


@given("un estudiante anotado en una comisión y otra abierta de la misma materia")
def anotado_con_otra(ctx):
    _dos_comisiones(ctx)
    apoyo._nuevo_estudiante(ctx)
    apoyo._anotar(ctx["headers"], ctx["comision"])


@given("un estudiante con una evaluación sin terminar y otra comisión abierta de la materia")
def a_medias(ctx):
    apoyo._en_aula(ctx)
    ctx["otra"] = apoyo._nueva("ma 10-12", ctx["aula"].materia_id)
    apoyo._empezar(ctx, "Parcial 1")


@given("un estudiante sin comisiones y una comisión cerrada")
def cerrada(ctx):
    sin_comisiones(ctx)
    apoyo._cerrar(ctx["comision"])


@given("un estudiante sin comisiones y una comisión sin docente")
def sin_docente(ctx):
    ctx["comision"] = apoyo._nueva(docente=None)
    apoyo._nuevo_estudiante(ctx)


@given("un estudiante sin comisiones y una comisión de una materia dada de baja")
def materia_de_baja(ctx):
    materia = run(apoyo._materia())
    ctx["comision"] = apoyo._nueva(materia=materia)
    run(apoyo._sql("UPDATE materia SET activa = false WHERE id = CAST(:id AS uuid)", id=materia))
    apoyo._nuevo_estudiante(ctx)


@given("un estudiante con la cuenta inactiva y una comisión abierta con docente")
def inactiva(ctx):
    sin_comisiones(ctx)
    run(
        apoyo._sql(
            "UPDATE usuario SET deshabilitada = true WHERE id = CAST(:id AS uuid)", id=ctx["id"]
        )
    )


@given("la cuenta de un docente y una comisión abierta con docente")
def de_docente(ctx):
    sin_comisiones(ctx)
    for sql in (
        "DELETE FROM estudiante WHERE id = CAST(:id AS uuid)",
        "INSERT INTO docente (id) VALUES (CAST(:id AS uuid))",
    ):
        run(apoyo._sql(sql, id=ctx["id"]))


@given("un estudiante sin comisiones y dos comisiones abiertas de la misma materia")
def dos_abiertas(ctx):
    _dos_comisiones(ctx)
    apoyo._nuevo_estudiante(ctx)


@when("el administrador consulta las comisiones de la cuenta")
def consulta(ctx):
    ctx["respuesta"] = run(_ver(ctx))


@when("el administrador lo inscribe en esa comisión")
@when("el administrador intenta inscribirlo en esa comisión")
@when("el administrador intenta inscribirla en esa comisión")
def inscribe(ctx):
    ctx["respuesta"] = run(_inscribir(ctx, ctx["comision"]))


@when("el administrador intenta inscribirlo en la otra")
def inscribe_en_la_otra(ctx):
    ctx["respuesta"] = run(_inscribir(ctx, ctx["otra"]))


@when("el administrador lo cambia a la otra comisión")
@when("el administrador intenta cambiarlo de comisión")
def cambia(ctx):
    ctx["respuesta"] = run(_cambiar(ctx, ctx["otra"]))


@when(parsers.re(r"un (?P<perfil>docente|estudiante) intenta verlo, inscribirlo y cambiarlo"))
def otro_perfil(ctx, perfil):
    quien = headers_de(uuid.uuid4(), TipoPerfil(perfil))
    ctx["estados"] = [
        run(pedido).status_code
        for pedido in (
            _ver(ctx, quien),
            _inscribir(ctx, ctx["comision"], quien),
            _cambiar(ctx, ctx["comision"], quien),
        )
    ]


@when("el administrador lo inscribe en las dos a la vez")
def a_la_vez(ctx):
    async def las_dos():
        return await asyncio.gather(_inscribir(ctx, ctx["comision"]), _inscribir(ctx, ctx["otra"]))

    ctx["estados"] = sorted(r.status_code for r in run(las_dos()))


@then("la ve entre las que cursa, con su materia y su horario")
def la_ve(ctx):
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text
    [cursada] = ctx["respuesta"].json()["cursando"]
    assert cursada["id"] == ctx["comision"]
    assert cursada["materia"] and cursada["horario"] == "lu 10-12"


@then(parsers.re(r"responde (?P<estado>201|404|422)"))
def responde(ctx, estado):
    assert ctx["respuesta"].status_code == int(estado), ctx["respuesta"].text


@then("el estudiante la ve entre las que cursa")
def la_ve_el_estudiante(ctx):
    assert [c["id"] for c in apoyo._consultar(ctx)["cursando"]] == [ctx["comision"]]


@then("ve esa actividad como finalizada")
def finalizada(ctx):
    mias = apoyo._mis_actividades(ctx, ctx["materia"])
    propia = next(a for a in mias if ctx["actividad"] in a.values())
    assert "inalizada" in str(propia), propia


@then("responde 200 y cursa solo la nueva")
def solo_la_nueva(ctx):
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text
    assert _cursando(ctx) == [ctx["otra"]]


@then(parsers.parse('la anterior figura como cursada con motivo "{motivo}"'))
def anterior(ctx, motivo):
    assert [c["motivo"] for c in apoyo._consultar(ctx)["anteriores"]] == [motivo]


@then(parsers.parse('responde 409 "{codigo}" con el mensaje "{mensaje}"'))
def rechazo_409(ctx, codigo, mensaje):
    assert ctx["respuesta"].status_code == 409, ctx["respuesta"].text
    detalle = ctx["respuesta"].json()["detail"]
    assert (detalle["codigo"], detalle["mensaje"]) == (codigo, mensaje)


@then("la inscripción se rechaza porque ya cursa la materia")
def ya_cursa(ctx):
    assert ctx["respuesta"].status_code == 409, ctx["respuesta"].text
    assert "ya_cursa_la_materia" in ctx["respuesta"].text


@then("sigue cursando solo la comisión de origen")
def origen(ctx):
    assert _cursando(ctx) == [ctx["comision"]]


@then("no cursa ninguna comisión")
def ninguna(ctx):
    assert apoyo._activas(ctx) == []


@then("las tres veces responde 403")
def las_tres(ctx):
    assert ctx["estados"] == [403, 403, 403]


@then("queda cursando una sola")
def una_sola(ctx):
    assert ctx["estados"] == [201, 409]
    assert len(_cursando(ctx)) == 1
