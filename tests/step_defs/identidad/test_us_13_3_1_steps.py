"""Steps BDD de `US-13.3.1`: el docente da de baja a un inscripto, contra la API."""

from __future__ import annotations

import uuid
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from src.shared.entities.tipo_perfil import TipoPerfil
from tests.integration.conftest import asignar_docente_a_comision_existente
from tests.integration.identidad.api._apoyo_de_alta_y_baja import (
    admin_suelto,
    limpiar_todo,
    pedir,
)
from tests.integration.inc6._helpers import headers_de
from tests.step_defs.identidad import test_us_13_2_3_steps as apoyo

pytestmark = pytest.mark.historia("US-13.3.1")

scenarios("../../features/identidad/US-13.3.1-baja-por-docente.feature")

run = apoyo.run


@pytest.fixture(autouse=True)
def base_limpia():
    run(limpiar_todo())
    yield
    run(limpiar_todo())


@pytest.fixture
def ctx() -> dict[str, Any]:
    return {}


def _docente() -> dict[str, str]:
    return headers_de(uuid.uuid4(), TipoPerfil.DOCENTE)


def _comision_con_docente(ctx) -> None:
    ctx["docente"] = _docente()
    ctx["materia"] = run(apoyo._materia())
    ctx["comision"] = apoyo._nueva(materia=ctx["materia"], docente=None)
    run(asignar_docente_a_comision_existente(ctx["comision"], ctx["docente"]))


def _listado(ctx) -> list[dict]:
    respuesta = run(pedir("GET", f"/comisiones/{ctx['comision']}/estudiantes", ctx["docente"]))
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def _dar_de_baja(ctx, quien: dict[str, str]) -> None:
    ruta = f"/comisiones/{ctx['comision']}/estudiantes/{ctx['id']}"
    ctx["respuesta"] = run(pedir("DELETE", ruta, quien))


def _sigue_anotado(ctx) -> None:
    assert apoyo._activas(ctx) == [ctx["comision"]]


@given("un estudiante anotado en una comisión de un docente")
def anotado(ctx):
    _comision_con_docente(ctx)
    apoyo._nuevo_estudiante(ctx)
    apoyo._anotar(ctx["headers"], ctx["comision"])


@given("un estudiante que dejó una comisión")
def dejo(ctx):
    anotado(ctx)
    apoyo._dejar(ctx)
    assert ctx["respuesta"].status_code == 204, ctx["respuesta"].text


@given("un estudiante que rindió una actividad de su comisión")
def rindio(ctx):
    apoyo._en_aula(ctx)
    ctx["docente"] = ctx["aula"].docente
    ctx["materia"] = ctx["aula"].materia_id
    apoyo._empezar(ctx)
    apoyo._terminar(ctx)
    ctx["eventos"] = apoyo._eventos_de_la_evaluacion(ctx)


@given("un estudiante con una evaluación empezada y sin terminar en una actividad de la comisión")
def a_medias(ctx):
    apoyo._en_aula(ctx)
    ctx["docente"] = ctx["aula"].docente
    apoyo._empezar(ctx, "Parcial 1")


@given("un estudiante anotado en una comisión que después se cerró")
def cerrada(ctx):
    anotado(ctx)
    apoyo._cerrar(ctx["comision"])


@given(parsers.parse("una comisión con estudiantes anotados en este orden: {nombres}"))
def en_orden(ctx, nombres):
    _comision_con_docente(ctx)
    for nombre in nombres.split(", "):
        cuerpo = {
            "nombre": nombre.strip('"'),
            "email": f"e.{uuid.uuid4()}@fiuner.edu.ar",
            "password": apoyo.CLAVE,
        }
        creado = run(pedir("POST", "/identidad/autoregistro/estudiante", json=cuerpo))
        assert creado.status_code == 201, creado.text
        headers = headers_de(uuid.UUID(creado.json()["id"]), TipoPerfil.ESTUDIANTE)
        apoyo._anotar(headers, ctx["comision"])


@when("el docente lo da de baja")
def baja_el_docente(ctx):
    _dar_de_baja(ctx, ctx["docente"])
    assert ctx["respuesta"].status_code == 204, ctx["respuesta"].text


@when("el administrador lo da de baja")
def baja_el_admin(ctx):
    _dar_de_baja(ctx, admin_suelto())


@when("el docente intenta darlo de baja")
def intenta_el_docente(ctx):
    _dar_de_baja(ctx, ctx["docente"])


@when("otro docente intenta darlo de baja")
def intenta_otro_docente(ctx):
    _dar_de_baja(ctx, _docente())


@when("otro estudiante intenta darlo de baja")
def intenta_otro_estudiante(ctx):
    _dar_de_baja(ctx, headers_de(uuid.uuid4(), TipoPerfil.ESTUDIANTE))


@when("consulta sus comisiones")
def consulta(ctx):
    ctx["listado"] = apoyo._consultar(ctx)


@when("vuelve a anotarse en la comisión")
def vuelve(ctx):
    apoyo._anotar(ctx["headers"], ctx["comision"])


@when("el docente consulta el listado")
def consulta_listado(ctx):
    ctx["nombres"] = [e["nombre"] for e in _listado(ctx)]


@then("responde 204 y deja de figurar en el listado de la comisión")
def ya_no_figura(ctx):
    assert ctx["respuesta"].status_code == 204, ctx["respuesta"].text
    assert ctx["id"] not in [e["id"] for e in _listado(ctx)]


@then(parsers.parse('el estudiante ve esa cursada como anterior con motivo "{motivo}"'))
def anterior_con_motivo(ctx, motivo):
    assert [c["motivo"] for c in apoyo._consultar(ctx)["anteriores"]] == [motivo]


@then(parsers.parse('esa cursada anterior tiene motivo "{motivo}"'))
def esa_con_motivo(ctx, motivo):
    assert [c["motivo"] for c in ctx["listado"]["anteriores"]] == [motivo]


@then("queda registrado que la baja la hizo el docente")
def autor_docente(ctx):
    assert apoyo._inscripciones(ctx, "estado = 'de_baja' AND baja_por <> estudiante_id") == 1


@then("su evaluación sigue guardada")
def guardada(ctx):
    assert apoyo._eventos_de_la_evaluacion(ctx) == ctx["eventos"]


@then("ve esa actividad como finalizada")
def finalizada(ctx):
    mias = apoyo._mis_actividades(ctx, ctx["materia"])
    propia = next(a for a in mias if ctx["actividad"] in a.values())
    assert "inalizada" in str(propia), propia


@then(parsers.parse('responde 409 "{codigo}" con el nombre de la actividad'))
def rechazo_409(ctx, codigo):
    assert ctx["respuesta"].status_code == 409, ctx["respuesta"].text
    detalle = ctx["respuesta"].json()["detail"]
    assert detalle["codigo"] == codigo
    assert detalle["actividades"] == ["Parcial 1"]
    assert detalle["mensaje"] == "Tiene sin terminar Parcial 1."


@then(parsers.re(r"responde (?P<estado>403|422)"))
def responde(ctx, estado):
    assert ctx["respuesta"].status_code == int(estado), ctx["respuesta"].text


@then("la baja se rechaza porque no está anotado")
def no_anotado(ctx):
    assert ctx["respuesta"].status_code == 409, ctx["respuesta"].text
    assert "inscripcion_no_activa" in ctx["respuesta"].text


@then("sigue anotado en la comisión")
def sigue(ctx):
    _sigue_anotado(ctx)


@then(parsers.parse("los ve en este orden: {nombres}"))
def orden(ctx, nombres):
    assert ctx["nombres"] == [n.strip('"') for n in nombres.split(", ")]
