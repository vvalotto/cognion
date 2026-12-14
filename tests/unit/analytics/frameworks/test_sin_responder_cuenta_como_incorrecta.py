"""Lo no respondido cuenta como incorrecto en los informes, igual que en la nota (`US-RT-10`)."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest

from src.actividad_evaluativa.frameworks.db.models import EventoModel
from src.analytics.frameworks.adapters.evaluacion_desempeno_consulta_port_in_process import (
    _respuestas_vigentes_de_stream,
    _resumen_de_stream,
)

pytestmark = pytest.mark.historia("US-RT-10")


def _evento(evaluacion_id: UUID, tipo: str, payload: dict, secuencia: int) -> EventoModel:
    return EventoModel(
        aggregate_type="Evaluacion",
        aggregate_id=evaluacion_id,
        sequence_number=secuencia,
        event_type=tipo,
        payload=payload,
        occurred_at=datetime(2026, 1, 1, tzinfo=UTC),
        schema_version=1,
    )


def _evaluacion(asignadas: list[UUID], respondidas: dict[UUID, bool]) -> list[EventoModel]:
    """Una evaluación finalizada: `asignadas` fue lo que se le dio, `respondidas` lo que contestó."""
    evaluacion_id, estudiante_id = uuid4(), uuid4()
    eventos = [
        _evento(
            evaluacion_id,
            "EvaluacionIniciada",
            {
                "actividad_id": str(uuid4()),
                "estudiante_id": str(estudiante_id),
                "preguntas_asignadas": [
                    {"pregunta_id": str(p), "orden": i} for i, p in enumerate(asignadas)
                ],
            },
            1,
        )
    ]
    for secuencia, (pregunta, correcta) in enumerate(respondidas.items(), start=2):
        eventos.append(
            _evento(
                evaluacion_id,
                "RespuestaRegistrada",
                {"pregunta_id": str(pregunta), "es_correcta": correcta},
                secuencia,
            )
        )
    eventos.append(
        _evento(evaluacion_id, "EvaluacionFinalizada", {"actor": "estudiante"}, len(eventos) + 1)
    )
    return eventos


def test_una_pregunta_sin_responder_figura_como_incorrecta():
    p1, p2, p3 = uuid4(), uuid4(), uuid4()

    respuestas = _respuestas_vigentes_de_stream(_evaluacion([p1, p2, p3], {p1: True}))

    assert {(r.pregunta_id, r.es_correcta) for r in respuestas} == {
        (p1, True),
        (p2, False),
        (p3, False),
    }


def test_el_resumen_de_1_bien_de_3_tiene_1_correcta_y_2_incorrectas():
    """El caso que mostraba 100 % en el informe y 3,3 en la nota."""
    p1, p2, p3 = uuid4(), uuid4(), uuid4()
    eventos = _evaluacion([p1, p2, p3], {p1: True})
    actividad_id = UUID(eventos[0].payload["actividad_id"])

    resumen = _resumen_de_stream(eventos, {actividad_id: uuid4()})

    assert resumen is not None
    assert (resumen.cantidad_correctas, resumen.cantidad_incorrectas) == (1, 2)
    assert resumen.cantidad_asignadas == 3


def test_una_respuesta_incorrecta_no_se_cuenta_dos_veces():
    p1, p2 = uuid4(), uuid4()

    respuestas = _respuestas_vigentes_de_stream(_evaluacion([p1, p2], {p1: False, p2: True}))

    assert sorted(r.es_correcta for r in respuestas) == [False, True]
