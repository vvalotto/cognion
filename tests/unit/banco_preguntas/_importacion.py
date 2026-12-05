"""Archivos de ejemplo de la importación (`US-MF-01`), compartidos por sus tests."""

from __future__ import annotations

from typing import Any


def opcion_multiple(texto: str = "¿Qué verifica?", **cambios: Any) -> dict[str, Any]:
    """Una pregunta de opción múltiple válida, con los campos que se quieran cambiar."""
    pregunta = {
        "tipo": "opcion_multiple",
        "texto": texto,
        "unidad_tematica": "Calidad",
        "tema": "Verificación",
        "dificultad": "medio",
        "importancia": "alto",
        "opciones": [
            {"texto": "Revisión de código", "es_correcta": True},
            {"texto": "Relevamiento", "es_correcta": False},
        ],
    }
    return {**pregunta, **cambios}


def verdadero_falso(texto: str = "Una prueba unitaria usa la base.", **cambios: Any) -> dict:
    """Una pregunta de verdadero/falso válida."""
    pregunta = {
        "tipo": "verdadero_falso",
        "texto": texto,
        "unidad_tematica": "Calidad",
        "tema": "Pruebas",
        "dificultad": "bajo",
        "importancia": "medio",
        "respuesta_correcta": False,
    }
    return {**pregunta, **cambios}


def archivo(*preguntas: Any) -> dict[str, Any]:
    """El archivo completo."""
    return {"version": 1, "preguntas": list(preguntas)}


def sin(pregunta: dict, campo: str) -> dict:
    """La pregunta sin un campo."""
    return {clave: valor for clave, valor in pregunta.items() if clave != campo}
