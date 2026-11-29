"""Guarda del tipo de pregunta, Incremento 12, Iteración 3 (`US-12.3.3`; `DM-05`, `AQ-01`).

Todo lo que depende del tipo está en Banco de Preguntas: Actividad Evaluativa no importa las plantillas concretas ni
nombra las claves del contenido de una respuesta, tampoco en sus adaptadores. Las excepciones solo pueden achicarse.
"""

from __future__ import annotations

import ast
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
AE = RAIZ / "src" / "actividad_evaluativa"
CLAVES_DE_RESPUESTA = {"opcion_indice", "valor"}

DEPENDEN_DEL_TIPO: list[str] = [
    "src/actividad_evaluativa/frameworks/adapters/pregunta_consulta_port_in_process.py",
    "src/actividad_evaluativa/frameworks/api/schemas.py",
    "src/actividad_evaluativa/use_cases/responder_pregunta_en_vivo.py",
]


def depende_del_tipo(codigo: str) -> bool:
    """¿Importa una plantilla concreta o usa como texto una clave del contenido?"""
    for nodo in ast.walk(ast.parse(codigo)):
        if isinstance(nodo, ast.ImportFrom) and any(
            alias.name.startswith("PreguntaPlantilla") for alias in nodo.names
        ):
            return True
        if isinstance(nodo, ast.Constant) and nodo.value in CLAVES_DE_RESPUESTA:
            return True
    return False


def test_la_guarda_detecta_las_dos_formas_de_depender() -> None:
    assert depende_del_tipo("from x import PreguntaPlantillaOpcionMultiple")
    assert depende_del_tipo('contenido.get("valor")')
    assert depende_del_tipo('"opcion_indice" in contenido')
    assert not depende_del_tipo('"""Menciona opcion_indice y valor en prosa."""')


def test_actividad_evaluativa_no_depende_del_tipo_de_pregunta() -> None:
    dependen = sorted(
        str(ruta.relative_to(RAIZ))
        for ruta in AE.rglob("*.py")
        if depende_del_tipo(ruta.read_text(encoding="utf-8"))
    )

    assert dependen == DEPENDEN_DEL_TIPO
