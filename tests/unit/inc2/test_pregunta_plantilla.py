import uuid

import pytest

from src.banco_preguntas.entities.dificultad import Dificultad
from src.banco_preguntas.entities.errors import (
    OpcionesInvalidas,
    PreguntaInactiva,
    PreguntaYaEliminada,
)
from src.banco_preguntas.entities.importancia import Importancia
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.banco_preguntas.entities.opcion import Opcion
from src.banco_preguntas.entities.pregunta_plantilla import (
    PreguntaPlantillaOpcionMultiple,
    PreguntaPlantillaVerdaderoFalso,
)


def _crear(opciones: list[Opcion]) -> PreguntaPlantillaOpcionMultiple:
    return PreguntaPlantillaOpcionMultiple.crear(
        banco_id=uuid.uuid4(),
        metadatos=MetadatosPregunta(
            texto="¿Cuál es la capital de Entre Ríos?",
            unidad_tematica="Unidad 1",
            tema="Arquitectura",
            dificultad=Dificultad.MEDIO,
            importancia=Importancia.ALTO,
        ),
        opciones=opciones,
    )


class TestPreguntaPlantillaOpcionMultipleCrear:
    def test_crea_con_tres_opciones_y_una_correcta(self):
        opciones = [
            Opcion(texto="Paraná", es_correcta=True),
            Opcion(texto="Concordia", es_correcta=False),
            Opcion(texto="Gualeguaychú", es_correcta=False),
        ]

        pregunta = _crear(opciones)

        assert pregunta.id is not None
        assert pregunta.opciones == opciones
        assert pregunta.activa is True

    def test_rechaza_ninguna_opcion_correcta(self):
        opciones = [
            Opcion(texto="Paraná", es_correcta=False),
            Opcion(texto="Concordia", es_correcta=False),
            Opcion(texto="Gualeguaychú", es_correcta=False),
        ]

        with pytest.raises(OpcionesInvalidas):
            _crear(opciones)

    def test_rechaza_mas_de_una_opcion_correcta(self):
        opciones = [
            Opcion(texto="Paraná", es_correcta=True),
            Opcion(texto="Concordia", es_correcta=True),
        ]

        with pytest.raises(OpcionesInvalidas):
            _crear(opciones)

    def test_rechaza_menos_de_dos_opciones(self):
        opciones = [Opcion(texto="Paraná", es_correcta=True)]

        with pytest.raises(OpcionesInvalidas):
            _crear(opciones)


class TestPreguntaPlantillaOpcionMultipleEditar:
    def test_edita_texto_y_opciones(self):
        pregunta = _crear(
            [
                Opcion(texto="Paraná", es_correcta=True),
                Opcion(texto="Concordia", es_correcta=False),
                Opcion(texto="Gualeguaychú", es_correcta=False),
            ]
        )
        nuevas_opciones = [
            Opcion(texto="Paraná", es_correcta=False),
            Opcion(texto="Concordia", es_correcta=True),
        ]

        nueva = pregunta.nueva_version(
            metadatos=MetadatosPregunta(
                texto="¿Cuál es la capital de la provincia de Entre Ríos?",
                unidad_tematica="Unidad 2",
                tema="Geografía",
                dificultad=Dificultad.BAJO,
                importancia=Importancia.MEDIO,
            ),
            opciones=nuevas_opciones,
        )

        assert nueva.id != pregunta.id
        assert nueva.texto == "¿Cuál es la capital de la provincia de Entre Ríos?"
        assert nueva.opciones == nuevas_opciones
        assert nueva.unidad_tematica == "Unidad 2"
        assert nueva.tema == "Geografía"
        assert nueva.dificultad == Dificultad.BAJO
        assert nueva.importancia == Importancia.MEDIO
        assert nueva.banco_id == pregunta.banco_id
        assert nueva.fecha_creacion == pregunta.fecha_creacion
        assert nueva.activa is True
        # la actual no se toca: darla de baja es del caso de uso, tras verificar el uso
        assert pregunta.activa is True
        assert pregunta.texto == "¿Cuál es la capital de Entre Ríos?"

    def test_rechaza_edicion_que_deja_sin_opcion_correcta(self):
        pregunta = _crear(
            [
                Opcion(texto="Paraná", es_correcta=True),
                Opcion(texto="Concordia", es_correcta=False),
            ]
        )

        with pytest.raises(OpcionesInvalidas):
            pregunta.nueva_version(
                metadatos=MetadatosPregunta(
                    texto=pregunta.texto,
                    unidad_tematica=pregunta.unidad_tematica,
                    tema=pregunta.tema,
                    dificultad=pregunta.dificultad,
                    importancia=pregunta.importancia,
                ),
                opciones=[
                    Opcion(texto="Paraná", es_correcta=False),
                    Opcion(texto="Concordia", es_correcta=False),
                ],
            )

    def test_rechaza_edicion_de_pregunta_inactiva(self):
        pregunta = _crear(
            [
                Opcion(texto="Paraná", es_correcta=True),
                Opcion(texto="Concordia", es_correcta=False),
            ]
        )
        pregunta.activa = False

        with pytest.raises(PreguntaInactiva):
            pregunta.nueva_version(
                metadatos=MetadatosPregunta(
                    texto=pregunta.texto,
                    unidad_tematica=pregunta.unidad_tematica,
                    tema=pregunta.tema,
                    dificultad=pregunta.dificultad,
                    importancia=pregunta.importancia,
                ),
                opciones=pregunta.opciones,
            )


class TestPreguntaPlantillaOpcionMultipleEliminar:
    def test_marca_activa_false(self):
        pregunta = _crear(
            [
                Opcion(texto="Paraná", es_correcta=True),
                Opcion(texto="Concordia", es_correcta=False),
            ]
        )

        pregunta.eliminar()

        assert pregunta.activa is False

    def test_rechaza_eliminar_pregunta_ya_eliminada(self):
        pregunta = _crear(
            [
                Opcion(texto="Paraná", es_correcta=True),
                Opcion(texto="Concordia", es_correcta=False),
            ]
        )
        pregunta.activa = False

        with pytest.raises(PreguntaYaEliminada):
            pregunta.eliminar()


def _crear_vf(respuesta_correcta: bool) -> PreguntaPlantillaVerdaderoFalso:
    return PreguntaPlantillaVerdaderoFalso.crear(
        banco_id=uuid.uuid4(),
        metadatos=MetadatosPregunta(
            texto="El sol es una estrella.",
            unidad_tematica="Unidad 1",
            tema="Astronomía",
            dificultad=Dificultad.MEDIO,
            importancia=Importancia.ALTO,
        ),
        respuesta_correcta=respuesta_correcta,
    )


class TestPreguntaPlantillaVerdaderoFalsoCrear:
    def test_crea_con_respuesta_verdadero(self):
        pregunta = _crear_vf(True)

        assert pregunta.id is not None
        assert pregunta.respuesta_correcta is True
        assert pregunta.activa is True

    def test_crea_con_respuesta_falso(self):
        pregunta = _crear_vf(False)

        assert pregunta.respuesta_correcta is False
        assert pregunta.activa is True


class TestPreguntaPlantillaVerdaderoFalsoEditar:
    def test_edita_texto_y_respuesta(self):
        pregunta = _crear_vf(True)

        nueva = pregunta.nueva_version(
            metadatos=MetadatosPregunta(
                texto="La luna es una estrella.",
                unidad_tematica="Unidad 2",
                tema="Geografía",
                dificultad=Dificultad.BAJO,
                importancia=Importancia.MEDIO,
            ),
            respuesta_correcta=False,
        )

        assert nueva.id != pregunta.id
        assert nueva.texto == "La luna es una estrella."
        assert nueva.respuesta_correcta is False
        assert nueva.tema == "Geografía"
        assert pregunta.activa is True
        assert pregunta.respuesta_correcta is True

    def test_sin_cambios_devuelve_la_misma_y_sigue_activa(self):
        pregunta = _crear_vf(True)

        misma = pregunta.nueva_version(
            metadatos=MetadatosPregunta(
                texto=pregunta.texto,
                unidad_tematica=pregunta.unidad_tematica,
                tema=pregunta.tema,
                dificultad=pregunta.dificultad,
                importancia=pregunta.importancia,
            ),
            respuesta_correcta=pregunta.respuesta_correcta,
        )

        assert misma is pregunta
        assert pregunta.activa is True

    def test_rechaza_edicion_de_pregunta_inactiva(self):
        pregunta = _crear_vf(True)
        pregunta.activa = False

        with pytest.raises(PreguntaInactiva):
            pregunta.nueva_version(
                metadatos=MetadatosPregunta(
                    texto=pregunta.texto,
                    unidad_tematica=pregunta.unidad_tematica,
                    tema=pregunta.tema,
                    dificultad=pregunta.dificultad,
                    importancia=pregunta.importancia,
                ),
                respuesta_correcta=pregunta.respuesta_correcta,
            )


class TestPreguntaPlantillaVerdaderoFalsoEliminar:
    def test_marca_activa_false(self):
        pregunta = _crear_vf(True)

        pregunta.eliminar()

        assert pregunta.activa is False

    def test_rechaza_eliminar_pregunta_ya_eliminada(self):
        pregunta = _crear_vf(True)
        pregunta.activa = False

        with pytest.raises(PreguntaYaEliminada):
            pregunta.eliminar()
