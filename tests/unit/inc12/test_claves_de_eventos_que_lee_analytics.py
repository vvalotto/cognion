"""Contrato de las claves del `payload` que Analytics lee (`ADR-032`, `AC-03`).

Analytics lee los eventos de Actividad Evaluativa por sus claves. Si allá se renombra una, este
test falla en vez del reporte. Y si Analytics empieza a leer otra, hay que declararla acá.
"""

from __future__ import annotations

import re
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import pytest

from src.actividad_evaluativa.entities import eventos, eventos_en_vivo

RAIZ = Path(__file__).resolve().parents[3]
AHORA = datetime.now(UTC)

CONTRATO = [
    (
        eventos.ActividadEvaluativaCreada(
            actividad_id=uuid4(),
            materia_id=uuid4(),
            fecha_apertura=AHORA,
            fecha_cierre=AHORA,
            cantidad_preguntas=1,
            cantidad_intentos_permitidos=1,
            ocurrido_en=AHORA,
        ),
        {"materia_id"},
    ),
    (
        eventos.EvaluacionIniciada(
            evaluacion_id=uuid4(),
            actividad_id=uuid4(),
            estudiante_id=uuid4(),
            preguntas_asignadas=[],
            ocurrido_en=AHORA,
        ),
        {"actividad_id", "estudiante_id", "preguntas_asignadas"},
    ),
    (
        eventos.RespuestaRegistrada(
            respuesta_id=uuid4(),
            evaluacion_id=uuid4(),
            pregunta_id=uuid4(),
            numero_intento=1,
            contenido={},
            es_correcta=True,
            ocurrido_en=AHORA,
        ),
        {"pregunta_id", "es_correcta"},
    ),
    (
        eventos_en_vivo.SesionEnVivoCreada(
            sesion_id=uuid4(),
            comision_id=uuid4(),
            materia_id=uuid4(),
            preguntas=[],
            tiempo_limite_por_pregunta_segundos=30,
            ocurrido_en=AHORA,
        ),
        {"comision_id"},
    ),
    (
        eventos_en_vivo.EstudianteUnido(sesion_id=uuid4(), estudiante_id=uuid4(), unido_en=AHORA),
        {"sesion_id", "estudiante_id"},
    ),
]


@pytest.mark.parametrize(
    ("evento", "claves"), CONTRATO, ids=[type(e).__name__ for e, _ in CONTRATO]
)
def test_el_evento_guarda_las_claves_que_analytics_lee(evento: object, claves: set[str]) -> None:
    """Cada clave declarada está en la forma persistida del evento."""
    assert claves <= evento.a_payload().keys()  # type: ignore[attr-defined]


def test_analytics_no_lee_claves_sin_declarar() -> None:
    """Las claves literales de los adaptadores son exactamente las del contrato."""
    adaptadores = (RAIZ / "src" / "analytics" / "frameworks" / "adapters").glob("*.py")
    leidas = {
        clave
        for ruta in adaptadores
        for clave in re.findall(
            r"payload(?:\[|\.get\()\s*[\"'](\w+)[\"']", ruta.read_text(encoding="utf-8")
        )
    }

    assert leidas == set().union(*(claves for _, claves in CONTRATO))
