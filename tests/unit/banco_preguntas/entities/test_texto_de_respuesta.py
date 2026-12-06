"""`texto_de_respuesta` de cada regla: cómo se escribe una respuesta, sin que quien la muestra conozca el tipo (`US-MF-03`)."""

import pytest

from src.banco_preguntas.entities.opcion import Opcion
from src.banco_preguntas.entities.regla_de_respuesta import (
    ReglaOpcionMultiple,
    ReglaVerdaderoFalso,
)

pytestmark = pytest.mark.historia("US-MF-03")

OPCIONES = (Opcion("Primera", False), Opcion("Segunda", True))


def test_verdadero_o_falso():
    regla = ReglaVerdaderoFalso(respuesta_correcta=True)

    assert regla.texto_de_respuesta({"valor": True}) == "Verdadero"
    assert regla.texto_de_respuesta({"valor": False}) == "Falso"


def test_opcion_multiple_escribe_el_texto_de_la_opcion_elegida():
    regla = ReglaOpcionMultiple(OPCIONES)

    assert regla.texto_de_respuesta({"opcion_indice": 0}) == "Primera"
    assert regla.texto_de_respuesta({"opcion_indice": 1}) == "Segunda"


@pytest.mark.parametrize("contenido", [{"opcion_indice": 7}, {"opcion_indice": -1}, {}])
def test_opcion_multiple_con_un_indice_que_no_corresponde_escribe_guion(contenido):
    assert ReglaOpcionMultiple(OPCIONES).texto_de_respuesta(contenido) == "—"
