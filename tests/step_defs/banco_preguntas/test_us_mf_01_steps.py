"""Escenarios de la importación de preguntas desde JSON (`US-MF-01`)."""

from __future__ import annotations

import asyncio

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from tests.step_defs.banco_preguntas._importacion_api import (
    activas,
    crear_banco,
    dar_de_baja_todas,
    enviar,
    limpiar,
)
from tests.step_defs.inc2._auth_headers import docente_asignado_a_materia, docente_headers
from tests.unit.banco_preguntas._importacion import (
    archivo,
    opcion_multiple,
    sin,
    verdadero_falso,
)

pytestmark = pytest.mark.historia("US-MF-01")

scenarios("../../features/banco_preguntas/US-MF-01-importar-preguntas-desde-json.feature")


def run(coro):
    """pytest-bdd no soporta steps async (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture(autouse=True)
def base_limpia():
    run(limpiar())
    yield
    run(limpiar())


@pytest.fixture
def ctx() -> dict:
    return {}


@given("un docente con una comisión en la materia del banco")
def docente_de_la_materia(ctx):
    materia_id, ctx["banco"] = run(crear_banco())
    _, ctx["headers"] = run(docente_asignado_a_materia(materia_id))


@given("un docente sin comisiones en la materia del banco")
def docente_ajeno(ctx):
    ctx["headers"] = docente_headers()


def _tres_nuevas() -> dict:
    return archivo(opcion_multiple(), verdadero_falso(), verdadero_falso("Otra afirmación."))


@given("un archivo con 3 preguntas nuevas")
def tres_nuevas(ctx):
    ctx["archivo"] = _tres_nuevas()


@given("un archivo con una pregunta de opción múltiple y una de verdadero o falso")
def una_de_cada(ctx):
    ctx["archivo"] = archivo(opcion_multiple(), verdadero_falso())


@given("un archivo con 2 preguntas inválidas y 1 válida")
def con_invalidas(ctx):
    ctx["archivo"] = archivo(
        opcion_multiple(dificultad="media"), verdadero_falso(), sin(verdadero_falso(), "tema")
    )


@given(
    parsers.re(r"un archivo (?P<problema>(con 201|sin preg|sin vers|con version|con un campo).*)")
)
def archivo_con_problema(ctx, problema):
    muchas = [verdadero_falso(f"p{i}") for i in range(201)]
    ctx["archivo"] = {
        "con 201 preguntas": archivo(*muchas),
        "sin preguntas": archivo(),
        "sin version": {"preguntas": [verdadero_falso()]},
        "con version 2": {"version": 2, "preguntas": [verdadero_falso()]},
        "con un campo desconocido en la raíz": {**archivo(verdadero_falso()), "materia": "x"},
    }[problema]


def _cargar(ctx, pregunta: dict) -> None:
    respuesta = run(enviar(ctx["banco"], archivo(pregunta), ctx["headers"]))
    assert respuesta.status_code == 201, respuesta.text
    ctx["previas"] = 1


@given("el banco tiene una pregunta de opción múltiple")
def banco_con_una(ctx):
    _cargar(ctx, opcion_multiple())


@given("el banco tiene una pregunta dada de baja")
def banco_con_una_de_baja(ctx):
    _cargar(ctx, opcion_multiple())
    run(dar_de_baja_todas(ctx["banco"]))
    ctx["previas"] = 0


@given("un archivo que la repite con otras mayúsculas, espacios y orden de opciones")
def repite_distinto_escrita(ctx):
    ctx["archivo"] = archivo(
        opcion_multiple(
            "  ¿QUÉ   verifica? ",
            opciones=[
                {"texto": "relevamiento", "es_correcta": False},
                {"texto": "REVISIÓN de  código", "es_correcta": True},
            ],
        )
    )


@given("que además trae dos veces una misma pregunta nueva")
def trae_dos_veces(ctx):
    ctx["archivo"]["preguntas"] += [verdadero_falso(), verdadero_falso()]


@given("un archivo con el mismo enunciado y distintas opciones")
def mismo_enunciado(ctx):
    ctx["archivo"] = archivo(
        opcion_multiple(
            opciones=[{"texto": "a", "es_correcta": True}, {"texto": "b", "es_correcta": False}]
        )
    )


@given("un archivo que la repite")
@given("un archivo que solo trae esa pregunta")
def la_repite(ctx):
    ctx["archivo"] = archivo(opcion_multiple())


@given("un archivo con un tema que el banco no usa")
def tema_nuevo(ctx):
    ctx["archivo"] = archivo(verdadero_falso(tema="Verificacion"))


@when("el docente pide la vista previa")
def pide_vista_previa(ctx):
    ctx["respuesta"] = run(enviar(ctx["banco"], ctx["archivo"], ctx["headers"], vista_previa=True))


@when("el docente importa el archivo")
def importa(ctx):
    ctx["respuesta"] = run(enviar(ctx["banco"], ctx["archivo"], ctx["headers"]))


@then("ve 3 preguntas a importar y 0 duplicadas")
def ve_tres(ctx):
    cuerpo = ctx["respuesta"].json()
    assert (len(cuerpo["a_importar"]), len(cuerpo["duplicadas"])) == (3, 0)


@then("el banco no cambia")
def banco_igual(ctx):
    assert len(run(activas(ctx["banco"]))) == ctx.get("previas", 0)


@then("el banco tiene esas 2 preguntas activas con sus metadatos")
def banco_con_dos(ctx):
    multiple, binaria = run(activas(ctx["banco"]))
    assert multiple.texto == "¿Qué verifica?"
    assert [o.es_correcta for o in multiple.opciones] == [True, False]
    assert (multiple.dificultad_valor, multiple.importancia_valor) == ("medio", "alto")
    assert (binaria.unidad_tematica, binaria.tema) == ("Calidad", "Pruebas")
    assert binaria.respuesta_correcta is False


@then(parsers.parse("la respuesta informa {agregadas:d} agregadas y {omitidas:d} omitidas"))
def informa(ctx, agregadas, omitidas):
    assert ctx["respuesta"].status_code == 201, ctx["respuesta"].text
    cuerpo = ctx["respuesta"].json()
    assert (cuerpo["agregadas"], cuerpo["omitidas"]) == (agregadas, omitidas)
    assert cuerpo["total_activas"] == len(run(activas(ctx["banco"])))


@then("ve todos los errores con su posición y campo")
def ve_errores(ctx):
    errores = ctx["respuesta"].json()["errores"]
    assert [(e["posicion"], e["campo"]) for e in errores] == [(1, "dificultad"), (3, "tema")]


@then("la importación se rechaza con 422")
def rechaza_422(ctx):
    assert ctx["respuesta"].status_code == 422


@then(parsers.parse('el archivo se rechaza por "{motivo}"'))
def rechaza_archivo(ctx, motivo):
    assert ctx["respuesta"].status_code == 200
    assert ctx["respuesta"].json()["rechazo"]["motivo"] == motivo


@then("ve avisado ese par de unidad y tema")
def ve_par(ctx):
    assert ctx["respuesta"].json()["pares_nuevos"] == [
        {"unidad_tematica": "Calidad", "tema": "Verificacion"}
    ]


@then("puede importar el archivo")
def puede_importar(ctx):
    assert run(enviar(ctx["banco"], ctx["archivo"], ctx["headers"])).status_code == 201


@then("se rechaza con 403")
def rechaza_403(ctx):
    assert ctx["respuesta"].status_code == 403
