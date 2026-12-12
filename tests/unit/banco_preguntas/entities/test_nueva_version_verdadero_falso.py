"""`US-RT-07`: la versión siguiente de un verdadero/falso no inventa su respuesta."""

from __future__ import annotations

import uuid

import pytest

from src.banco_preguntas.entities.dificultad import Dificultad
from src.banco_preguntas.entities.errors import PreguntaInactiva, RespuestaCorrectaFaltante
from src.banco_preguntas.entities.importancia import Importancia
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.banco_preguntas.entities.pregunta_plantilla import PreguntaPlantillaVerdaderoFalso

pytestmark = pytest.mark.historia("US-RT-07")

METADATOS = MetadatosPregunta(
    texto="El sol es una estrella.",
    unidad_tematica="U1",
    tema="T1",
    dificultad=Dificultad.MEDIO,
    importancia=Importancia.ALTO,
)


def _pregunta(respuesta: bool = True) -> PreguntaPlantillaVerdaderoFalso:
    return PreguntaPlantillaVerdaderoFalso.crear(
        banco_id=uuid.uuid4(), metadatos=METADATOS, respuesta_correcta=respuesta
    )


def test_sin_respuesta_levanta_y_no_modifica_la_pregunta():
    pregunta = _pregunta(True)

    with pytest.raises(RespuestaCorrectaFaltante):
        pregunta.nueva_version(METADATOS, None)

    assert pregunta.respuesta_correcta is True and pregunta.activa is True


def test_falso_explicito_crea_la_version_siguiente():
    pregunta = _pregunta(True)

    nueva = pregunta.nueva_version(METADATOS, False)

    assert nueva is not pregunta and nueva.respuesta_correcta is False


def test_sin_cambios_devuelve_la_misma_pregunta():
    pregunta = _pregunta(True)

    assert pregunta.nueva_version(METADATOS, True) is pregunta


def test_una_pregunta_inactiva_se_rechaza_antes_que_la_respuesta_faltante():
    pregunta = _pregunta(True)
    pregunta.activa = False

    with pytest.raises(PreguntaInactiva):
        pregunta.nueva_version(METADATOS, None)
