"""Lectura del archivo y su coincidencia con el JSON Schema (`US-MF-01`, `ADR-036`)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from src.banco_preguntas.entities.importacion_preguntas import analizar_importacion
from src.banco_preguntas.frameworks.api.lectura_de_importacion import leer_archivo
from src.banco_preguntas.interface_adapters.controllers.lectura_importada import a_lectura
from tests.unit.banco_preguntas._importacion import (
    archivo,
    opcion_multiple,
    sin,
    verdadero_falso,
)

pytestmark = pytest.mark.historia("US-MF-01")

RAIZ = Path(__file__).resolve().parents[4]
ESQUEMA = json.loads(
    (RAIZ / ".claude/skills/generar-preguntas/preguntas-v1.schema.json").read_text("utf-8")
)


def _opciones(*correctas: bool) -> list[dict]:
    return [{"texto": f"o{i}", "es_correcta": c} for i, c in enumerate(correctas)]


VALIDOS = {
    "una de cada tipo": archivo(opcion_multiple(), verdadero_falso()),
    "200 preguntas": archivo(*[verdadero_falso(f"p{i}") for i in range(200)]),
    "largos al límite": archivo(
        opcion_multiple("x" * 2000, unidad_tematica="u" * 200, tema="t" * 200)
    ),
}

RECHAZADOS = {
    "version": [
        {"preguntas": [verdadero_falso()]},
        {"version": 2, "preguntas": [verdadero_falso()]},
        {"version": "1", "preguntas": [verdadero_falso()]},
    ],
    "sin_preguntas": [{"version": 1}, archivo(), {"version": 1, "preguntas": "x"}],
    "demasiadas": [archivo(*[verdadero_falso(f"p{i}") for i in range(201)])],
    "campo_desconocido": [{**archivo(verdadero_falso()), "materia": "IS"}],
}

CON_ERRORES = {
    "no es un objeto": (5, "pregunta"),
    "sin tipo": (sin(verdadero_falso(), "tipo"), "tipo"),
    "tipo desconocido": (verdadero_falso(tipo="abierta"), "tipo"),
    "tipo no textual": (verdadero_falso(tipo=["x"]), "tipo"),
    "sin texto": (sin(verdadero_falso(), "texto"), "texto"),
    "texto vacío": (verdadero_falso(texto=""), "texto"),
    "texto largo": (verdadero_falso(texto="x" * 2001), "texto"),
    "texto numérico": (verdadero_falso(texto=3), "texto"),
    "tema largo": (verdadero_falso(tema="t" * 201), "tema"),
    "dificultad inválida": (verdadero_falso(dificultad="media"), "dificultad"),
    "campo de más": (verdadero_falso(nota="x"), "nota"),
    "respuesta como texto": (verdadero_falso(respuesta_correcta="false"), "respuesta_correcta"),
    "sin respuesta": (sin(verdadero_falso(), "respuesta_correcta"), "respuesta_correcta"),
    "sin opciones": (sin(opcion_multiple(), "opciones"), "opciones"),
    "opciones no es lista": (opcion_multiple(opciones="a"), "opciones"),
    "una sola opción": (opcion_multiple(opciones=_opciones(True)), "opciones"),
    "dos correctas": (opcion_multiple(opciones=_opciones(True, True)), "opciones"),
    "ninguna correcta": (opcion_multiple(opciones=_opciones(False, False)), "opciones"),
    "opción no objeto": (opcion_multiple(opciones=["a", "b"]), "opciones[1]"),
    "es_correcta numérica": (
        opcion_multiple(
            opciones=[{"texto": "a", "es_correcta": 1}, {"texto": "b", "es_correcta": False}]
        ),
        "opciones[1].es_correcta",
    ),
    "opción larga": (
        opcion_multiple(
            opciones=[
                {"texto": "a" * 501, "es_correcta": True},
                {"texto": "b", "es_correcta": False},
            ]
        ),
        "opciones[1].texto",
    ),
}


def _analizar(contenido: dict):
    leido = leer_archivo(contenido)
    errores = analizar_importacion([a_lectura(p) for p in leido.preguntas], []).errores
    return leido.motivo, errores


def _cumple_el_esquema(contenido: dict) -> bool:
    return Draft202012Validator(ESQUEMA).is_valid(contenido)


def test_el_esquema_es_valido() -> None:
    Draft202012Validator.check_schema(ESQUEMA)


@pytest.mark.parametrize("nombre", VALIDOS)
def test_servidor_y_esquema_aceptan(nombre: str) -> None:
    assert _analizar(VALIDOS[nombre]) == (None, ())
    assert _cumple_el_esquema(VALIDOS[nombre])


@pytest.mark.parametrize(
    ("motivo", "contenido"), [(m, c) for m, casos in RECHAZADOS.items() for c in casos]
)
def test_servidor_y_esquema_rechazan_el_archivo(motivo: str, contenido: dict) -> None:
    assert leer_archivo(contenido).motivo == motivo
    assert not _cumple_el_esquema(contenido)


@pytest.mark.parametrize("nombre", CON_ERRORES)
def test_servidor_y_esquema_rechazan_la_pregunta(nombre: str) -> None:
    pregunta, campo = CON_ERRORES[nombre]

    motivo, errores = _analizar(archivo(pregunta))

    assert motivo is None
    assert campo in [e.campo for e in errores]
    assert all(e.posicion == 1 and e.problema for e in errores)
    assert not _cumple_el_esquema(archivo(pregunta))


def test_informa_todos_los_errores_de_todas_las_preguntas() -> None:
    mala = opcion_multiple(dificultad="media", opciones=_opciones(True, True))

    _, errores = _analizar(archivo(mala, verdadero_falso(), sin(verdadero_falso(), "tema")))

    assert [(e.posicion, e.campo) for e in errores] == [
        (1, "dificultad"),
        (1, "opciones"),
        (3, "tema"),
    ]
    assert errores[0].problema == "«media» no es válido. Usá alto, medio o bajo."


@pytest.mark.parametrize(
    "ruta",
    ["frontend/public/ejemplo-preguntas.json", ".claude/skills/generar-preguntas/SKILL.md"],
)
def test_los_ejemplos_publicados_son_validos(ruta: str) -> None:
    texto = (RAIZ / ruta).read_text("utf-8")
    if ruta.endswith(".md"):
        texto = texto.split("```json", 1)[1].split("```", 1)[0]
    contenido = json.loads(texto)

    assert _analizar(contenido) == (None, ())
    assert _cumple_el_esquema(contenido)
