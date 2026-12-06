"""`constancia`: hora de Argentina, nombre del archivo, texto de las respuestas y armado del documento."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest

from src.actividad_evaluativa.entities.constancia import (
    SIN_DATO,
    SIN_RESPONDER,
    EncabezadoDeConstancia,
    armar_constancia,
    hora_argentina,
)
from src.actividad_evaluativa.entities.evaluacion import Evaluacion
from src.actividad_evaluativa.entities.revision_evaluacion import (
    DetallePreguntaRevision,
    RevisionEvaluacion,
)

pytestmark = pytest.mark.historia("US-MF-03")


def test_la_hora_va_en_argentina_utc_menos_tres():
    assert hora_argentina(datetime(2026, 8, 9, 17, 32, tzinfo=UTC)) == "09/08/2026 14:32"


def test_la_hora_cruza_la_medianoche_hacia_el_dia_anterior():
    assert hora_argentina(datetime(2026, 8, 9, 1, 5, tzinfo=UTC)) == "08/08/2026 22:05"


def test_un_instante_sin_zona_se_toma_como_utc():
    assert hora_argentina(datetime(2026, 8, 9, 17, 32)) == "09/08/2026 14:32"


def test_sin_instante_se_imprime_el_guion():
    assert hora_argentina(None) == SIN_DATO


def _fila(orden, *, propio, correcto, es_correcta, texto="¿?"):
    """`propio` y `correcto` son los textos que escribió el Banco; `None` si no hay respuesta o no se muestra."""
    return DetallePreguntaRevision(
        pregunta_id=uuid4(),
        orden=orden,
        texto=texto,
        respondida=propio is not None,
        contenido_propio=None if propio is None else {"x": 1},
        es_correcta=es_correcta,
        contenido_correcto=None if correcto is None else {"x": 2},
        opciones=None,
        texto_propio=propio,
        texto_correcto=correcto,
    )


def _revision(filas, finalizada_en=datetime(2026, 8, 9, 17, 32, tzinfo=UTC)):
    correctas = sum(1 for fila in filas if fila.es_correcta)
    return RevisionEvaluacion(
        evaluacion_id=uuid4(),
        cantidad_preguntas=len(filas),
        cantidad_correctas=correctas,
        cantidad_incorrectas=len(filas) - correctas,
        detalle=filas,
        actividad_id=uuid4(),
        estudiante_id=uuid4(),
        finalizada_en=finalizada_en,
    )


def _armar(revision):
    encabezado = EncabezadoDeConstancia(
        estudiante="María González",
        email="maria@ejemplo.edu.ar",
        materia="Ingeniería de Software",
        comision="Lunes 18 a 20",
        actividad="Autoevaluación",
    )
    return armar_constancia(revision, encabezado, datetime(2026, 8, 9, 17, 40, tzinfo=UTC))


def test_la_constancia_lleva_los_datos_y_el_resultado():
    revision = _revision(
        [
            _fila(0, propio="Verdadero", correcto=None, es_correcta=True),
            _fila(1, propio="Verdadero", correcto="Falso", es_correcta=False),
        ]
    )

    constancia = _armar(revision)

    assert constancia.evaluacion_id == revision.evaluacion_id
    assert (constancia.estudiante, constancia.email) == ("María González", "maria@ejemplo.edu.ar")
    assert (constancia.materia, constancia.comision) == ("Ingeniería de Software", "Lunes 18 a 20")
    assert constancia.actividad == "Autoevaluación"
    assert constancia.finalizada == "09/08/2026 14:32"
    assert constancia.generada == "09/08/2026 14:40"
    assert (constancia.cantidad_correctas, constancia.cantidad_preguntas) == (1, 2)


def test_la_respuesta_correcta_solo_figura_si_falló():
    constancia = _armar(
        _revision(
            [
                _fila(
                    0,
                    propio="Sí",
                    correcto=None,
                    es_correcta=True,
                ),
                _fila(
                    1,
                    propio="No",
                    correcto="Sí",
                    es_correcta=False,
                ),
                _fila(2, propio=None, correcto="Falso", es_correcta=False),
            ]
        )
    )

    acertada, errada, sin_responder = constancia.preguntas
    assert (acertada.respuesta, acertada.respuesta_correcta) == ("Sí", None)
    assert (errada.respuesta, errada.respuesta_correcta) == ("No", "Sí")
    assert (sin_responder.respuesta, sin_responder.respuesta_correcta) == (SIN_RESPONDER, "Falso")


def test_las_preguntas_van_numeradas_por_el_orden_de_la_evaluacion():
    constancia = _armar(
        _revision(
            [
                _fila(2, propio="Verdadero", correcto=None, es_correcta=True, texto="tercera"),
                _fila(0, propio="Verdadero", correcto=None, es_correcta=True, texto="primera"),
                _fila(1, propio="Verdadero", correcto=None, es_correcta=True, texto="segunda"),
            ]
        )
    )

    assert [(p.numero, p.enunciado) for p in constancia.preguntas] == [
        (1, "primera"),
        (2, "segunda"),
        (3, "tercera"),
    ]


def test_sin_fecha_de_finalizacion_se_imprime_el_guion():
    constancia = _armar(_revision([], finalizada_en=None))

    assert constancia.finalizada == SIN_DATO


def test_la_evaluacion_registra_cuando_finalizó():
    ahora = datetime(2026, 8, 9, 17, 32, tzinfo=UTC)
    evaluacion, iniciada = Evaluacion.crear(uuid4(), uuid4(), [], ahora)
    assert evaluacion.finalizada_en is None

    finalizada = evaluacion.finalizar("estudiante", ahora)
    reconstruida = Evaluacion.reconstruir([iniciada, finalizada])

    assert evaluacion.finalizada_en == ahora
    assert reconstruida.finalizada_en == ahora
