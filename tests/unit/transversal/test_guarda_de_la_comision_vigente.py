"""Guarda: ningún contexto vuelve a preguntar por «la comisión del estudiante» (`US-13.1.2`).

Un estudiante tiene varias inscripciones. `Usuario.comision_vigente_id` sobrevive solo dentro de
Identidad, para mostrar la comisión en la administración de cuentas (lo retira #814).
"""

from pathlib import Path

import pytest

pytestmark = pytest.mark.historia("US-13.1.2")

SRC = Path(__file__).resolve().parents[3] / "src"
PROHIBIDOS = ("comision_vigente", "comision_del_estudiante")


@pytest.mark.parametrize(
    "contexto",
    [
        "actividad_evaluativa",
        "analytics",
        "banco_preguntas",
        "notificaciones",
        "trabajos_practicos",
        "composicion",
        "shared",
    ],
)
def test_nadie_fuera_de_identidad_lee_la_comision_vigente(contexto):
    hallados = [
        str(archivo.relative_to(SRC))
        for archivo in (SRC / contexto).rglob("*.py")
        if any(p in archivo.read_text(encoding="utf-8") for p in PROHIBIDOS)
    ]
    assert hallados == []


def test_la_interfaz_publica_de_identidad_no_la_ofrece():
    texto = (SRC / "identidad" / "publico.py").read_text(encoding="utf-8")
    assert not any(p in texto for p in PROHIBIDOS)
