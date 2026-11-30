"""Reglas de respuesta por tipo de pregunta (`US-12.3.3`, `DM-05`)."""

from uuid import uuid4

import pytest

from src.banco_preguntas.entities.dificultad import Dificultad
from src.banco_preguntas.entities.errors import FormaDeRespuestaInvalida
from src.banco_preguntas.entities.importancia import Importancia
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.banco_preguntas.entities.opcion import Opcion
from src.banco_preguntas.entities.pregunta_plantilla import (
    PreguntaPlantillaOpcionMultiple,
    PreguntaPlantillaVerdaderoFalso,
)
from src.banco_preguntas.entities.regla_de_respuesta import (
    ReglaOpcionMultiple,
    ReglaVerdaderoFalso,
)
from src.shared.entities.errors import ReglaViolada

OPCIONES = [Opcion("A", False), Opcion("B", True)]
METADATOS = MetadatosPregunta("Enunciado", "Unidad", "Tema", Dificultad.MEDIO, Importancia.ALTO)
VF = ReglaVerdaderoFalso(True)
OM = ReglaOpcionMultiple(tuple(OPCIONES))


@pytest.mark.parametrize(
    "contenido",
    [{}, {"opcion_indice": 0}, {"valor": "true"}, {"valor": 1}, {"valor": True, "otra": 1}],
)
def test_verdadero_falso_rechaza_otra_forma(contenido: dict) -> None:
    with pytest.raises(FormaDeRespuestaInvalida):
        VF.validar(contenido)


@pytest.mark.parametrize(
    "contenido",
    [
        {},
        {"valor": True},
        {"opcion_indice": "1"},
        {"opcion_indice": True},
        {"opcion_indice": 1.0},
        {"opcion_indice": -1},
        {"opcion_indice": 1, "otra": 1},
    ],
)
def test_opcion_multiple_rechaza_otra_forma(contenido: dict) -> None:
    with pytest.raises(FormaDeRespuestaInvalida):
        OM.validar(contenido)


def test_la_forma_invalida_es_una_regla_violada() -> None:
    """Así el manejador de errores la responde con 422 (`ADR-029`)."""
    assert issubclass(FormaDeRespuestaInvalida, ReglaViolada)


def test_verdadero_falso() -> None:
    VF.validar({"valor": False})
    assert VF.tipo == "verdadero_falso"
    assert VF.es_correcta({"valor": True}) is True
    assert VF.es_correcta({"valor": False}) is False
    assert VF.contenido_correcto() == {"valor": True}
    assert VF.textos_de_opciones() is None
    assert VF.clave_de_histograma({"valor": True}) == "verdadero"
    assert VF.clave_de_histograma({"valor": False}) == "falso"


def test_opcion_multiple() -> None:
    OM.validar({"opcion_indice": 0})
    assert OM.tipo == "opcion_multiple"
    assert OM.es_correcta({"opcion_indice": 1}) is True
    assert OM.es_correcta({"opcion_indice": 0}) is False
    assert OM.contenido_correcto() == {"opcion_indice": 1}
    assert OM.textos_de_opciones() == ["A", "B"]
    assert OM.clave_de_histograma({"opcion_indice": 1}) == "1"


def test_un_indice_fuera_de_rango_se_acepta_como_incorrecto() -> None:
    """La pregunta pudo editarse mientras se rendía (D2)."""
    OM.validar({"opcion_indice": 7})
    assert OM.es_correcta({"opcion_indice": 7}) is False


def test_cada_plantilla_da_acceso_a_su_regla() -> None:
    vf = PreguntaPlantillaVerdaderoFalso.crear(uuid4(), METADATOS, False)
    om = PreguntaPlantillaOpcionMultiple.crear(uuid4(), METADATOS, OPCIONES)

    assert vf.regla == ReglaVerdaderoFalso(False)
    assert om.regla == ReglaOpcionMultiple(tuple(OPCIONES))
