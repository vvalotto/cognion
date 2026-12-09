"""Gateway SQLAlchemy que implementa `SesionesEnVivoQueryPort` (US-6.3.2).

Agrupa los eventos crudos de la tabla `events` en memoria en vez de mantener una proyección
sincronizada aparte — mismo criterio que `SQLAlchemyEvaluacionActivaQueryRepository`
(`US-3.2.4`): a esta escala (una sesión activa por Comisión a la vez) evita una migración
nueva, sin riesgo de que la proyección se desincronice.
"""

from __future__ import annotations

from itertools import groupby
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo import EstadoSesionEnVivo
from src.actividad_evaluativa.entities.eventos_en_vivo import SesionEnVivoCreada
from src.actividad_evaluativa.entities.ports.sesiones_en_vivo_query_port import (
    SesionEnVivoResumen,
    SesionesEnVivoQueryPort,
)
from src.actividad_evaluativa.frameworks.db.models import EventoModel

AGGREGATE_TYPE_SESION = "ActividadEvaluativaEnVivo"
_EVENT_TYPE_ELIMINADA = "SesionEnVivoEliminada"

_ESTADO_POR_EVENTO = {
    "SesionEnVivoIniciada": EstadoSesionEnVivo.EN_CURSO,
    "SesionEnVivoFinalizada": EstadoSesionEnVivo.FINALIZADA,
    "SesionEnVivoCancelada": EstadoSesionEnVivo.CANCELADA,
}


class SQLAlchemySesionesEnVivoQueryRepository(SesionesEnVivoQueryPort):
    """Deriva el resumen de cada sesión en vivo agrupando `events` en memoria."""

    def __init__(self, session: AsyncSession) -> None:
        """Recibe la sesión async a usar en la consulta."""
        self._session = session

    async def listar(
        self, comision_id: UUID, estados: list[EstadoSesionEnVivo]
    ) -> list[SesionEnVivoResumen]:
        """Agrupa todos los eventos de la sesión por stream, filtra por Comisión y estados."""
        resumenes = [
            resumen
            for eventos in await _streams_vigentes(self._session)
            if (resumen := _resumen_de_stream(eventos)).comision_id == comision_id
            and resumen.estado in estados
        ]
        resumenes.sort(key=lambda resumen: resumen.creada_en, reverse=True)
        return resumenes

    async def listar_sin_terminar_con_pregunta(
        self, pregunta_id: UUID
    ) -> list[SesionEnVivoResumen]:
        """Las sesiones en espera o en curso cuyo set fijado al crearse incluye la pregunta."""
        sin_terminar = (EstadoSesionEnVivo.EN_ESPERA, EstadoSesionEnVivo.EN_CURSO)
        resumenes = [
            _resumen_de_stream(eventos)
            for eventos in await _streams_vigentes(self._session)
            if _tiene_la_pregunta(eventos[0].payload, pregunta_id)
            and _resumen_de_stream(eventos).estado in sin_terminar
        ]
        resumenes.sort(key=lambda resumen: resumen.creada_en, reverse=True)
        return resumenes


async def _streams_vigentes(session: AsyncSession) -> list[list[EventoModel]]:
    """Los eventos de cada sesión, en orden, sin las que fueron eliminadas."""
    resultado = await session.execute(
        select(EventoModel)
        .where(EventoModel.aggregate_type == AGGREGATE_TYPE_SESION)
        .order_by(EventoModel.aggregate_id, EventoModel.sequence_number)
    )
    streams = [
        list(grupo) for _, grupo in groupby(resultado.scalars().all(), key=lambda m: m.aggregate_id)
    ]
    return [
        eventos
        for eventos in streams
        if not any(evento.event_type == _EVENT_TYPE_ELIMINADA for evento in eventos)
    ]


def _tiene_la_pregunta(payload: dict[str, Any], pregunta_id: UUID) -> bool:
    """Indica si el set de preguntas del evento de creación incluye `pregunta_id`."""
    creada = SesionEnVivoCreada.desde_payload(payload)
    return any(p.pregunta_id == pregunta_id for p in creada.preguntas)


def _resumen_de_stream(eventos: list[EventoModel]) -> SesionEnVivoResumen:
    """Deriva un `SesionEnVivoResumen` del stream completo (ya ordenado) de una sesión.

    Extraída a función de módulo, testeable sin sesión de BD (mismo criterio que
    `_resumen_de_stream` en `evaluacion_activa_query_repository.py`).
    """
    primero = eventos[0]
    payload = primero.payload
    estado = EstadoSesionEnVivo.EN_ESPERA
    for evento in eventos:
        estado = _ESTADO_POR_EVENTO.get(evento.event_type, estado)
    return SesionEnVivoResumen(
        id=primero.aggregate_id,
        comision_id=UUID(payload["comision_id"]),
        materia_id=UUID(payload["materia_id"]),
        cantidad_preguntas=len(payload["preguntas"]),
        tiempo_limite_por_pregunta_segundos=payload["tiempo_limite_por_pregunta_segundos"],
        estado=estado,
        creada_en=primero.occurred_at,
        unidad_tematica=payload.get("unidad_tematica"),
        tema=payload.get("tema"),
    )
