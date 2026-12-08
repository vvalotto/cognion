"""Steps BDD de `US-MF-03`: el estudiante exporta a PDF su evaluación (escenarios `@backend`)."""

from __future__ import annotations

import asyncio
import re

import pytest
from pytest_bdd import given, parsers, scenario, then, when

from tests.step_defs.actividad_evaluativa._constancia_api import (
    crear_actividad,
    docente_ajeno,
    evaluacion_finalizada,
    iniciar,
    leer_pdf,
    limpiar,
    pedir,
    pedir_constancia,
    preparar_aula,
)

pytestmark = pytest.mark.historia("US-MF-03")

FEATURE = "../../features/actividad_evaluativa/US-MF-03-exportar-evaluacion-pdf.feature"

ESCENARIOS_DE_BACKEND = [
    "Descargar la constancia de una evaluación finalizada",
    "La respuesta correcta solo se imprime si falló",
    "Evaluación finalizada por vencimiento",
    "Una evaluación sin finalizar no genera constancia",
    "La evaluación de otro estudiante no existe",
    "Una evaluación inexistente no existe",
    "El docente no exporta",
    "Caracteres especiales en los enunciados",
    "Nombre del archivo",
    "Una evaluación larga",
]

for _nombre in ESCENARIOS_DE_BACKEND:

    @scenario(FEATURE, _nombre)
    def _escenario():  # pragma: no cover - lo ejecuta pytest-bdd
        pass

    _escenario.__name__ = "test_" + re.sub(r"\W+", "_", _nombre.lower())
    globals()[_escenario.__name__] = _escenario
del _escenario


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture(autouse=True)
def base_limpia():
    run(limpiar())
    yield
    run(limpiar())


@pytest.fixture
def context():
    return {}


def _pdf(context):
    respuesta = context["response"]
    assert respuesta.status_code == 200, respuesta.text
    return leer_pdf(respuesta.content)


def _bloque(texto: str, numero: int) -> str:
    """El texto de la pregunta `numero`, desde su número hasta el de la siguiente."""
    coincidencia = re.search(rf"^{numero}\. .*?(?=^\d+\. |^Evaluación |\Z)", texto, re.S | re.M)
    assert coincidencia, f"no está la pregunta {numero}"
    return coincidencia.group(0)


@given("un estudiante de una comisión con una actividad de período abierto de 3 preguntas")
def aula(context):
    context["aula"] = run(preparar_aula(3))


# --- Evaluaciones finalizadas ---


@given("el estudiante finalizó su evaluación con 2 respuestas correctas y 1 incorrecta")
def finalizo_2_de_3(context):
    context["evaluacion"] = run(evaluacion_finalizada(context["aula"], [True, True, False]))


@given("el estudiante finalizó su evaluación con una acertada, una errada y una sin responder")
def finalizo_mixta(context):
    context["evaluacion"] = run(evaluacion_finalizada(context["aula"], [True, False, None]))


@given("la evaluación del estudiante finalizó porque venció la actividad")
def finalizo_por_vencimiento(context):
    aula = context["aula"]
    actividad_id = run(crear_actividad(aula, 3))
    context["evaluacion"] = run(iniciar(aula.estudiante, actividad_id))
    assert (
        run(pedir("POST", f"/actividades/{actividad_id}/cerrar", aula.docente)).status_code == 200
    )


@given(parsers.parse("la evaluación del estudiante está {estado}"))
def sin_finalizar(context, estado):
    aula = context["aula"]
    context["evaluacion"] = run(iniciar(aula.estudiante, run(crear_actividad(aula, 3))))
    if estado == "suspendida":
        evaluacion_id = context["evaluacion"]["id"]
        suspendida = run(pedir("POST", f"/evaluaciones/{evaluacion_id}/suspender", aula.estudiante))
        assert suspendida.status_code == 200, suspendida.text


@given("otro estudiante finalizó su evaluación")
def finalizo_otro(context):
    aula = context["aula"]
    actividad_id = run(crear_actividad(aula, 3))
    context["evaluacion"] = run(iniciar(aula.otro_estudiante, actividad_id))
    run(
        pedir(
            "POST", f"/evaluaciones/{context['evaluacion']['id']}/finalizar", aula.otro_estudiante
        )
    )


@given(
    parsers.parse(
        'el estudiante finalizó una evaluación cuyo enunciado lleva tildes, ñ, comillas tipográficas y "≥"'
    )
)
def finalizo_con_caracteres_especiales(context):
    aula = context["aula"]
    evaluacion = run(evaluacion_finalizada(aula, [True, True, True]))
    context["evaluacion"] = evaluacion
    # Los enunciados vienen del banco: se reescribe el de la primera pregunta con los caracteres pedidos.
    from sqlalchemy import text

    from src.shared.frameworks.db import unidad_de_trabajo

    async def reescribir():
        async with unidad_de_trabajo() as session:
            await session.execute(
                text("UPDATE pregunta_plantilla SET texto = :t WHERE id = :id"),
                {
                    "t": "¿Qué señal “indica” que x ≥ 3?",
                    "id": evaluacion["preguntas_asignadas"][0]["pregunta_id"],
                },
            )

    run(reescribir())


@given(parsers.parse('el estudiante finalizó su evaluación de la actividad "{titulo}"'))
def finalizo_con_titulo(context, titulo):
    context["evaluacion"] = run(evaluacion_finalizada(context["aula"], [True, True, True], titulo))


@given("una actividad de 50 preguntas con la evaluación finalizada")
def finalizo_de_50(context):
    context["aula"] = run(preparar_aula(50))
    context["evaluacion"] = run(evaluacion_finalizada(context["aula"], [True, False] * 25))


# --- Pedidos ---


@when("pide la constancia")
def pide_la_constancia(context):
    context["response"] = run(
        pedir_constancia(context["aula"].estudiante, context["evaluacion"]["id"])
    )


@when("el estudiante pide la constancia de esa evaluación")
def pide_la_de_otro(context):
    context["response"] = run(
        pedir_constancia(context["aula"].estudiante, context["evaluacion"]["id"])
    )


@when("el estudiante pide la constancia de una evaluación que no existe")
def pide_inexistente(context):
    import uuid

    context["response"] = run(pedir_constancia(context["aula"].estudiante, uuid.uuid4()))


@when("un docente pide la constancia")
def docente_pide(context):
    context["response"] = run(pedir_constancia(docente_ajeno(), context["evaluacion"]["id"]))


# --- Resultados ---


@then("recibe un PDF")
def recibe_un_pdf(context):
    assert context["response"].status_code == 200, context["response"].text
    assert context["response"].headers["content-type"] == "application/pdf"
    assert context["response"].content.startswith(b"%PDF")


@then("el documento trae sus datos, la materia, la comisión, el título y la fecha de finalización")
def trae_los_datos(context):
    _, texto = _pdf(context)
    for esperado in ("Estudiante", "@fiuner.edu.ar", "lu 10-12", "Parcial 1"):
        assert esperado in texto
    assert re.search(r"Finalizada \d{2}/\d{2}/\d{4} \d{2}:\d{2}", texto)


@then(parsers.parse('el documento dice "{frase}"'))
def el_documento_dice(context, frase):
    assert frase in _pdf(context)[1]


@then("el documento trae el identificador de la evaluación")
def trae_el_identificador(context):
    assert context["evaluacion"]["id"] in _pdf(context)[1]


@then("la pregunta acertada no muestra la respuesta correcta")
def acertada_sin_correcta(context):
    assert "Respuesta correcta" not in _bloque(_pdf(context)[1], 1)


@then("la pregunta errada muestra la respuesta correcta")
def errada_con_correcta(context):
    assert "Respuesta correcta: Verdadero" in _bloque(_pdf(context)[1], 2)


@then('la pregunta sin responder dice "Sin responder" y muestra la respuesta correcta')
def sin_responder_con_correcta(context):
    bloque = _bloque(_pdf(context)[1], 3)
    assert "Sin responder" in bloque
    assert "Respuesta correcta: Verdadero" in bloque


@then("el documento muestra esos caracteres")
def muestra_los_caracteres(context):
    assert "¿Qué señal “indica” que x ≥ 3?" in _pdf(context)[1]


@then(parsers.parse('el archivo se llama "{nombre}"'))
def el_archivo_se_llama(context, nombre):
    assert f'filename="{nombre}"' in context["response"].headers["content-disposition"]


@then("recibe un PDF de más de una página")
def mas_de_una_pagina(context):
    paginas, _ = _pdf(context)
    assert paginas > 1


@then(parsers.parse("se rechaza con {codigo:d}"))
def se_rechaza(context, codigo):
    assert context["response"].status_code == codigo, context["response"].text


@then("responde que no existe")
def no_existe(context):
    assert context["response"].status_code == 404, context["response"].text
