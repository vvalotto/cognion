"""`US-12.3.2`: en un evento nuevo, `occurred_at` es el mismo instante que lleva el payload (`ADR-002`).

Requiere una base descartable (`DATABASE_URL` inline). Usa un stream propio.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

from src.actividad_evaluativa.entities.eventos import EvaluacionReanudada
from src.actividad_evaluativa.entities.eventos_registro import para_almacenar
from src.actividad_evaluativa.frameworks.event_store.sqlalchemy_event_store import (
    SQLAlchemyEventStore,
)


async def test_occurred_at_es_el_instante_del_hecho(session) -> None:
    stream, instante = uuid.uuid4(), datetime(2026, 11, 29, 12, 30, 15, 123456, tzinfo=UTC)
    almacen = SQLAlchemyEventStore(session)

    await almacen.append(
        "Evaluacion",
        stream,
        0,
        [para_almacenar(EvaluacionReanudada(evaluacion_id=stream, ocurrido_en=instante))],
    )

    [evento] = await almacen.load("Evaluacion", stream)
    assert evento.occurred_at == instante
    assert datetime.fromisoformat(evento.payload["ocurrido_en"]) == instante
