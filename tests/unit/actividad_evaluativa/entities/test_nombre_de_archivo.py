"""`nombre_de_archivo`: el nombre con el que el navegador guarda la constancia."""

import pytest

from src.actividad_evaluativa.entities.nombre_de_archivo import nombre_de_archivo

pytestmark = pytest.mark.historia("US-MF-03")


@pytest.mark.parametrize(
    ("titulo", "esperado"),
    [
        ("Autoevaluación Unidad 1", "evaluacion-autoevaluacion-unidad-1.pdf"),
        ("Autoevaluación: Unidad 1 (Ñandú)", "evaluacion-autoevaluacion-unidad-1-nandu.pdf"),
        ("  Parcial   ##  ", "evaluacion-parcial.pdf"),
        ("¡¿?!", "evaluacion.pdf"),
        ("", "evaluacion.pdf"),
        ("日本語", "evaluacion.pdf"),
    ],
)
def test_nombre_del_archivo(titulo, esperado):
    assert nombre_de_archivo(titulo) == esperado
