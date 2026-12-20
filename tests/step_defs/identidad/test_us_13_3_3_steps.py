"""Steps BDD de `US-13.3.3`: reabrir y reactivar no dejan a nadie en dos, contra la API."""

from __future__ import annotations

import asyncio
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

pytestmark = pytest.mark.historia("US-13.3.3")

scenarios("../../features/identidad/US-13.3.3-reapertura-con-conflicto.feature")

run = apoyo.run


@pytest.fixture(autouse=True)
def base_limpia():
    run(limpiar_todo())
    yield
    run(limpiar_todo())


@pytest.fixture
def ctx() -> dict[str, Any]:
    return {}


def _docente_de(comision: str) -> dict[str, str]:
    filas = run(
        apoyo._sql(
            "SELECT docente_id FROM comision_docentes WHERE comision_id = CAST(:id AS uuid)",
            id=comision,
        )
    )
    return headers_de(filas[0][0], TipoPerfil.DOCENTE)


def _reabrir(ctx):
    return pedir("POST", f"/comisiones/{ctx['comision']}/reabrir", _docente_de(ctx["comision"]))


def _nombrar(estudiante_id: str, nombre: str) -> None:
    run(
        apoyo._sql(
            "UPDATE usuario SET nombre = :nombre WHERE id = CAST(:id AS uuid)",
            nombre=nombre,
            id=estudiante_id,
        )
    )


def _inscripto_en_dos(comision: str, materia: str, horario: str, nombre: str) -> tuple:
    """Se anota en `comision`, que se cierra aparte, y después en otra de la materia."""
    id_, headers = apoyo._estudiante()
    _nombrar(id_, nombre)
    apoyo._anotar(headers, comision)
    apoyo._cerrar(comision)
    otra = apoyo._nueva(horario, materia)
    apoyo._anotar(headers, otra)
    run(apoyo._sql("UPDATE comision SET cerrada = false WHERE id = CAST(:id AS uuid)", id=comision))
    return id_, headers, otra


def _con_choque(ctx) -> None:
    ctx["materia"] = run(apoyo._materia())
    ctx["comision"] = apoyo._nueva("vi 9-11", ctx["materia"])
    ctx["id"], ctx["headers"], ctx["otra"] = _inscripto_en_dos(
        ctx["comision"], ctx["materia"], "lu 18-20", "Lucía Acosta"
    )
    apoyo._cerrar(ctx["comision"])


def _estado(ctx) -> tuple[bool, bool]:
    filas = run(
        apoyo._sql(
            "SELECT activa, cerrada FROM comision WHERE id = CAST(:id AS uuid)", id=ctx["comision"]
        )
    )
    return filas[0][0], filas[0][1]


@given("una comisión cerrada con un inscripto que cursa la materia en otra comisión abierta")
def choque(ctx):
    _con_choque(ctx)


@given("una comisión cerrada con dos inscriptos que cursan la materia en otras comisiones abiertas")
def dos_choques(ctx):
    materia = run(apoyo._materia())
    ctx["comision"] = apoyo._nueva("vi 9-11", materia)
    personas = [("Martín Gómez", "mi 10-12"), ("Lucía Acosta", "lu 18-20")]
    estudiantes = []
    for nombre, _ in personas:
        id_, headers = apoyo._estudiante()
        _nombrar(id_, nombre)
        apoyo._anotar(headers, ctx["comision"])
        estudiantes.append(headers)
    apoyo._cerrar(ctx["comision"])
    for headers, (_, horario) in zip(estudiantes, personas, strict=True):
        apoyo._anotar(headers, apoyo._nueva(horario, materia))


@given("la cuenta de ese estudiante está inactiva")
def inactiva(ctx):
    run(
        apoyo._sql(
            "UPDATE usuario SET deshabilitada = true WHERE id = CAST(:id AS uuid)", id=ctx["id"]
        )
    )


@given("ese estudiante deja la otra comisión")
def deja_la_otra(ctx):
    apoyo._dejar(ctx, ctx["otra"])
    assert ctx["respuesta"].status_code == 204, ctx["respuesta"].text


@given(parsers.parse("una comisión cerrada con un inscripto que además está en {otra}"))
def ademas_en(ctx, otra):
    materia = run(apoyo._materia())
    ctx["comision"] = apoyo._nueva("vi 9-11", materia)
    ctx["id"], ctx["headers"] = apoyo._estudiante()
    apoyo._anotar(ctx["headers"], ctx["comision"])
    apoyo._cerrar(ctx["comision"])
    segunda = apoyo._nueva("lu 18-20", None if "otra materia" in otra else materia)
    apoyo._anotar(ctx["headers"], segunda)
    if "cerrada" in otra:
        apoyo._cerrar(segunda)
    if "deshabilitada" in otra:
        apoyo._deshabilitar("comision", segunda)


@given("una comisión cerrada de la que un estudiante fue dado de baja y ahora cursa en otra")
def dado_de_baja(ctx):
    materia = run(apoyo._materia())
    ctx["comision"] = apoyo._nueva("vi 9-11", materia)
    id_, headers = apoyo._estudiante()
    apoyo._anotar(headers, ctx["comision"])
    baja = run(pedir("DELETE", f"/comisiones/{ctx['comision']}/estudiantes/{id_}", admin_suelto()))
    assert baja.status_code == 204, baja.text
    apoyo._cerrar(ctx["comision"])
    apoyo._anotar(headers, apoyo._nueva("lu 18-20", materia))


@given("una comisión deshabilitada con un inscripto que cursa la materia en otra comisión abierta")
def deshabilitada(ctx):
    materia = run(apoyo._materia())
    ctx["comision"] = apoyo._nueva("vi 9-11", materia)
    ctx["id"], ctx["headers"] = apoyo._estudiante()
    apoyo._anotar(ctx["headers"], ctx["comision"])
    apoyo._deshabilitar("comision", ctx["comision"])
    apoyo._anotar(ctx["headers"], apoyo._nueva("lu 18-20", materia))


@given("una comisión cerrada y deshabilitada con un inscripto que cursa la materia en otra")
def cerrada_y_deshabilitada(ctx):
    _con_choque(ctx)
    apoyo._deshabilitar("comision", ctx["comision"])


@given("una comisión cerrada con un inscripto y otra abierta de la misma materia")
def cerrada_y_otra(ctx):
    materia = run(apoyo._materia())
    ctx["comision"] = apoyo._nueva("vi 9-11", materia)
    ctx["id"], ctx["headers"] = apoyo._estudiante()
    apoyo._anotar(ctx["headers"], ctx["comision"])
    apoyo._cerrar(ctx["comision"])
    ctx["otra"] = apoyo._nueva("lu 18-20", materia)


@when("el docente la reabre")
def reabre(ctx):
    ctx["respuesta"] = run(_reabrir(ctx))


@when("el administrador la reactiva")
def reactiva(ctx):
    ctx["respuesta"] = run(pedir("POST", f"/comisiones/{ctx['comision']}/activar", admin_suelto()))


@when("el docente la reabre a la vez que el estudiante se anota en la otra")
def a_la_vez(ctx):
    reabrir = _reabrir(ctx)

    async def las_dos():
        anotarse = pedir(
            "POST", apoyo.INSCRIPCIONES, ctx["headers"], json={"comision_id": ctx["otra"]}
        )
        return await asyncio.gather(reabrir, anotarse)

    ctx["estados"] = [r.status_code for r in run(las_dos())]


@then(parsers.parse('responde 422 "{codigo}"'))
def rechazo(ctx, codigo):
    assert ctx["respuesta"].status_code == 422, ctx["respuesta"].text
    assert ctx["respuesta"].json()["detail"]["codigo"] == codigo


@then("la respuesta nombra al estudiante con el horario de la otra comisión")
def nombra(ctx):
    assert ctx["respuesta"].json()["detail"]["estudiantes"] == [
        {"nombre": "Lucía Acosta", "horario": "lu 18-20"}
    ]


@then("la respuesta lista a los dos ordenados por nombre")
def lista_dos(ctx):
    assert ctx["respuesta"].json()["detail"]["estudiantes"] == [
        {"nombre": "Lucía Acosta", "horario": "lu 18-20"},
        {"nombre": "Martín Gómez", "horario": "mi 10-12"},
    ]


@then("la comisión sigue cerrada")
def sigue_cerrada(ctx):
    assert _estado(ctx) == (True, True)


@then("la comisión sigue deshabilitada")
def sigue_deshabilitada(ctx):
    assert _estado(ctx)[0] is False


@then("responde 200 y la comisión queda abierta")
def abierta(ctx):
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text
    assert _estado(ctx) == (True, False)


@then("responde 200")
def responde_200(ctx):
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text


@then(parsers.parse('al reabrirla el docente responde 422 "{codigo}"'))
def al_reabrir(ctx, codigo):
    reabre(ctx)
    rechazo(ctx, codigo)


@then("el estudiante queda cursando una sola")
def una_sola(ctx):
    assert ctx["estados"] in ([200, 409], [422, 201]), ctx["estados"]
    abiertas = run(
        apoyo._sql(
            "SELECT count(*) FROM inscripcion i JOIN comision c ON c.id = i.comision_id "
            "WHERE i.estudiante_id = CAST(:id AS uuid) AND i.estado = 'activa' "
            "AND c.activa AND NOT c.cerrada",
            id=ctx["id"],
        )
    )
    assert abiertas[0][0] == 1
