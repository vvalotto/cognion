"""Steps BDD de `US-13.2.4`: el desempeño por comisión y los datos de las cursadas anteriores."""

from __future__ import annotations

from typing import Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from tests.integration.conftest import asignar_docente_a_comision_existente
from tests.integration.identidad.api._apoyo_de_alta_y_baja import admin_suelto, pedir
from tests.step_defs.actividad_evaluativa import _constancia_api as evaluaciones
from tests.step_defs.actividad_evaluativa._eliminacion_api import crear_actividad
from tests.step_defs.identidad.test_us_13_2_3_steps import (  # noqa: F401  (fixtures y apoyo)
    _anotado_en_nueva,
    _anotar,
    _cerrar,
    _consultar,
    _dejar,
    _en_aula,
    _materia_de,
    _nueva,
    _nuevo_estudiante,
    base_limpia,
    ctx,
    run,
)

pytestmark = pytest.mark.historia("US-13.2.4")

scenarios("../../features/identidad/US-13.2.4-portal-varias-comisiones.feature")


def _rendir(ctx, titulo: str, comision: str) -> str:
    """El estudiante rinde y termina una actividad de una pregunta dirigida a `comision`."""
    actividad = run(crear_actividad(ctx["aula"], "en curso", titulo, [comision]))
    evaluacion = run(evaluaciones.iniciar(ctx["headers"], actividad))
    run(evaluaciones.responder(ctx["headers"], evaluacion, 0, True))
    run(evaluaciones.finalizar(ctx["headers"], evaluacion["id"]))
    return actividad


def _desempeno(ctx, comision: str | None = None, headers: dict | None = None):
    comision = comision or ctx["comision"]
    return run(
        pedir(
            "GET",
            f"/analytics/materias/{ctx['materia']}/mi-desempeno",
            ctx["headers"] if headers is None else headers,
            params={"comision_id": comision},
        )
    )


def _cuerpo(ctx) -> dict:
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text
    return ctx["respuesta"].json()


def _en_aula_con_materia(ctx) -> None:
    _en_aula(ctx)
    ctx["materia"] = ctx["aula"].materia_id


# --- A. Datos de las cursadas anteriores ---


@given("un estudiante que dejó una comisión de una materia")
def dejo_una(ctx):
    _nuevo_estudiante(ctx)
    ctx["comision"] = _anotado_en_nueva(ctx)
    _dejar(ctx)
    assert ctx["respuesta"].status_code == 204, ctx["respuesta"].text


@given("un estudiante anotado en una comisión que después se cerró")
def anotado_y_cerrada(ctx):
    _nuevo_estudiante(ctx)
    ctx["comision"] = _anotado_en_nueva(ctx)
    _cerrar(ctx["comision"])


@when("consulta sus comisiones")
def consulta(ctx):
    ctx["comisiones"] = _consultar(ctx)


@then("la cursada anterior trae el identificador de esa materia")
@then("la cursada anterior trae el identificador de su materia")
def trae_materia(ctx):
    (anterior,) = ctx["comisiones"]["anteriores"]
    assert anterior["id"] == ctx["comision"]
    assert anterior["materia_id"] == _materia_de(ctx["comision"])


# --- B. Desempeño de una comisión que ya no cursa ---


@given(
    parsers.re(
        r'un estudiante que rindió la actividad "(?P<titulo>[^"]+)" en una comisión que después dejó'
    )
)
def rindio_y_dejo(ctx, titulo):
    _en_aula_con_materia(ctx)
    _rendir(ctx, titulo, ctx["comision"])
    _dejar(ctx)
    assert ctx["respuesta"].status_code == 204, ctx["respuesta"].text


@given("un estudiante que rindió una actividad sin título en una comisión que después dejó")
def rindio_sin_titulo_y_dejo(ctx):
    _en_aula_con_materia(ctx)
    _rendir(ctx, "", ctx["comision"])
    _dejar(ctx)
    assert ctx["respuesta"].status_code == 204, ctx["respuesta"].text


@given(
    parsers.re(
        r'un estudiante que rindió la actividad "(?P<titulo>[^"]+)" en la comisión que cursa'
    )
)
def rindio_en_la_que_cursa(ctx, titulo):
    _en_aula_con_materia(ctx)
    _rendir(ctx, titulo, ctx["comision"])


@given("un estudiante que dejó una comisión sin haber rendido nada")
def dejo_sin_rendir(ctx):
    _en_aula_con_materia(ctx)
    _dejar(ctx)
    assert ctx["respuesta"].status_code == 204, ctx["respuesta"].text


@when("pide su desempeño de la materia, de esa comisión")
def pide_desempeno(ctx):
    ctx["respuesta"] = _desempeno(ctx)


@then(
    parsers.re(
        r've esa evaluación con el título "(?P<titulo>[^"]+)" y la fecha de apertura de la actividad$'
    )
)
def ve_titulo_y_fecha(ctx, titulo):
    (evaluacion,) = _cuerpo(ctx)["evaluaciones"]
    assert evaluacion["actividad_titulo"] == titulo
    assert evaluacion["actividad_apertura"]


@then(parsers.re(r've esa evaluación con el título "(?P<titulo>[^"]+)"$'))
def ve_titulo(ctx, titulo):
    (evaluacion,) = _cuerpo(ctx)["evaluaciones"]
    assert evaluacion["actividad_titulo"] == titulo


@then("el título viene vacío y la fecha de apertura viene informada")
def titulo_vacio(ctx):
    (evaluacion,) = _cuerpo(ctx)["evaluaciones"]
    assert evaluacion["actividad_titulo"] == ""
    assert evaluacion["actividad_apertura"]


@then("recibe el resumen en cero y sin evaluaciones")
def resumen_en_cero(ctx):
    cuerpo = _cuerpo(ctx)
    assert cuerpo["evaluaciones"] == []
    assert cuerpo["resumen"]["cantidad_evaluaciones"] == 0
    assert cuerpo["resumen"]["total_correctas"] == 0


# --- C. Recursar ---


@given(
    parsers.re(
        r'un estudiante que rindió "(?P<titulo>[^"]+)" en una comisión cerrada de una materia'
    )
)
def rindio_en_cerrada(ctx, titulo):
    _en_aula_con_materia(ctx)
    ctx["cerrada"] = ctx["comision"]
    _rendir(ctx, titulo, ctx["cerrada"])
    _cerrar(ctx["cerrada"])


@given(
    parsers.re(r'que ahora cursa otra comisión de esa materia, donde rindió "(?P<titulo>[^"]+)"')
)
def ahora_cursa_otra(ctx, titulo):
    ctx["actual"] = _nueva("martes", ctx["materia"])
    run(asignar_docente_a_comision_existente(ctx["actual"], ctx["aula"].docente))
    _anotar(ctx["headers"], ctx["actual"])
    _rendir(ctx, titulo, ctx["actual"])


@when("pide su desempeño de la materia, de cada comisión")
def pide_de_cada_una(ctx):
    ctx["de_la_cerrada"] = _desempeno(ctx, ctx["cerrada"])
    ctx["de_la_actual"] = _desempeno(ctx, ctx["actual"])


@then(parsers.re(r'de la cerrada ve solo "(?P<titulo>[^"]+)"'))
def de_la_cerrada(ctx, titulo):
    assert ctx["de_la_cerrada"].status_code == 200, ctx["de_la_cerrada"].text
    titulos = [e["actividad_titulo"] for e in ctx["de_la_cerrada"].json()["evaluaciones"]]
    assert titulos == [titulo]


@then(parsers.re(r'de la que cursa ve solo "(?P<titulo>[^"]+)"'))
def de_la_actual(ctx, titulo):
    assert ctx["de_la_actual"].status_code == 200, ctx["de_la_actual"].text
    titulos = [e["actividad_titulo"] for e in ctx["de_la_actual"].json()["evaluaciones"]]
    assert titulos == [titulo]


# --- Permisos ---


@given("un estudiante y una comisión en la que nunca estuvo inscripto")
def sin_inscripcion(ctx):
    _nuevo_estudiante(ctx)
    ctx["comision"] = _nueva()
    ctx["materia"] = _materia_de(ctx["comision"])


@given(parsers.re(r"(?P<quien>un docente|un administrador|alguien sin sesión)$"))
def otro_rol(ctx, quien):
    _en_aula_con_materia(ctx)
    ctx["otro"] = {
        "un docente": ctx["aula"].docente,
        "un administrador": admin_suelto(),
        "alguien sin sesión": {},
    }[quien]


@when("intenta pedir un desempeño por comisión")
def intenta_por_comision(ctx):
    ctx["respuesta"] = _desempeno(ctx, headers=ctx["otro"])


@then(parsers.re(r"recibe (?P<codigo>\d+)$"))
def recibe(ctx, codigo):
    assert ctx["respuesta"].status_code == int(codigo), ctx["respuesta"].text
