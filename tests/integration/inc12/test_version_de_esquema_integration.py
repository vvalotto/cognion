"""Versión de esquema de cada evento contra PostgreSQL real (`US-12.3.1`, `ADR-002`).

Requiere una base descartable (`DATABASE_URL` inline). Cada test usa un stream propio.
"""

from __future__ import annotations

import uuid

from sqlalchemy import text

from src.actividad_evaluativa.entities.ports.event_store_port import (
    VERSION_INICIAL,
    EventoParaAlmacenar,
)
from src.actividad_evaluativa.frameworks.event_store.sqlalchemy_event_store import (
    SQLAlchemyEventStore,
)

AGGREGATE = "Evaluacion"


class TestVersionDeEsquema:
    async def test_un_evento_sin_version_indicada_se_guarda_con_la_inicial(self, session) -> None:
        stream = uuid.uuid4()
        almacen = SQLAlchemyEventStore(session)

        await almacen.append(AGGREGATE, stream, 0, [EventoParaAlmacenar("A", {"x": 1})])

        [evento] = await almacen.load(AGGREGATE, stream)
        assert VERSION_INICIAL == 1
        assert evento.schema_version == VERSION_INICIAL

    async def test_se_devuelve_la_version_con_la_que_se_escribio(self, session) -> None:
        stream = uuid.uuid4()
        almacen = SQLAlchemyEventStore(session)

        await almacen.append(
            AGGREGATE, stream, 0, [EventoParaAlmacenar("A", {"x": 1}, schema_version=2)]
        )

        [evento] = await almacen.load(AGGREGATE, stream)
        assert evento.schema_version == 2

    async def test_una_fila_insertada_sin_la_columna_queda_en_la_inicial(self, session) -> None:
        """Así inserta la `1.0.1`: volver a esa imagen no rompe la escritura."""
        stream = uuid.uuid4()
        await session.execute(
            text(
                "INSERT INTO events (id, aggregate_type, aggregate_id, sequence_number, "
                "event_type, payload, occurred_at) "
                "VALUES (:id, :tipo, :stream, 1, 'A', '{\"x\": 1}', now())"
            ),
            {"id": uuid.uuid4(), "tipo": AGGREGATE, "stream": stream},
        )
        await session.commit()

        [evento] = await SQLAlchemyEventStore(session).load(AGGREGATE, stream)
        assert evento.schema_version == VERSION_INICIAL
        assert evento.payload == {"x": 1}
