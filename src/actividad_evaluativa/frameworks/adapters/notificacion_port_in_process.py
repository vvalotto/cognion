"""Adaptador de `NotificacionPort` — llamada in-process a BC Notificaciones (`US-5.1.2`).

Usa solo la interfaz pública de Notificaciones (`ADR-033`, `US-12.4.3`), que recibe ya armada.
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.actividad_evaluativa.entities.ports.notificacion_port import NotificacionPort
from src.notificaciones.publico import AvisosDeNotificaciones


class NotificacionPortInProcess(NotificacionPort):
    """Implementa `NotificacionPort` sobre la interfaz pública de Notificaciones."""

    def __init__(self, avisos: AvisosDeNotificaciones) -> None:
        """Recibe la interfaz de avisos de Notificaciones."""
        self._avisos = avisos

    async def notificar_apertura(
        self,
        actividad_id: UUID,
        materia_id: UUID,
        materia_nombre: str,
        titulo: str,
        fecha_apertura: datetime,
        fecha_cierre: datetime,
        comisiones_ids: list[UUID],
    ) -> None:
        """Delega en los avisos de Notificaciones — ver ahí el manejo de fallos de envío."""
        await self._avisos.avisar_apertura(
            actividad_id,
            materia_id,
            materia_nombre,
            titulo,
            fecha_apertura,
            fecha_cierre,
            comisiones_ids,
        )

    async def notificar_cierre(
        self,
        actividad_id: UUID,
        materia_id: UUID,
        materia_nombre: str,
        titulo: str,
        comisiones_ids: list[UUID],
    ) -> None:
        """Delega en los avisos de Notificaciones — ver ahí el manejo de fallos de envío."""
        await self._avisos.avisar_cierre(
            actividad_id, materia_id, materia_nombre, titulo, comisiones_ids
        )

    async def notificar_eliminacion(
        self,
        actividad_id: UUID,
        materia_id: UUID,
        materia_nombre: str,
        titulo: str,
        comisiones_ids: list[UUID],
    ) -> None:
        """Delega en los avisos de Notificaciones — ver ahí el manejo de fallos de envío."""
        await self._avisos.avisar_eliminacion(
            actividad_id, materia_id, materia_nombre, titulo, comisiones_ids
        )


def crear_adaptador_de_notificaciones(session: AsyncSession) -> NotificacionPortInProcess:
    """Arma el adaptador con la interfaz de Notificaciones sobre `session`."""
    return NotificacionPortInProcess(AvisosDeNotificaciones(session))
