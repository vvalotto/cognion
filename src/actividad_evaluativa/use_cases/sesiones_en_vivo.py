"""Acceso al stream de una sesión en vivo, compartido por sus casos de uso (`US-12.3.2`)."""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo import (
    ActividadEvaluativaEnVivo,
)
from src.actividad_evaluativa.entities.errors import SesionNoExiste
from src.actividad_evaluativa.entities.eventos_base import EventoDeDominio
from src.actividad_evaluativa.entities.eventos_registro import historia, para_almacenar
from src.actividad_evaluativa.entities.ports.event_store_port import EventStorePort

AGGREGATE_TYPE_SESION = "ActividadEvaluativaEnVivo"


class SesionesEnVivo:
    """Carga una sesión desde su stream y le agrega el evento que emitió una operación."""

    def __init__(self, event_store: EventStorePort) -> None:
        """Recibe el event store del BC."""
        self._event_store = event_store

    async def cargar(self, sesion_id: UUID) -> tuple[ActividadEvaluativaEnVivo, int]:
        """Reconstruye la sesión y devuelve además la longitud de su stream.

        Levanta `SesionNoExiste`.
        """
        eventos = await self._event_store.load(AGGREGATE_TYPE_SESION, sesion_id)
        if not eventos:
            raise SesionNoExiste(sesion_id)
        return ActividadEvaluativaEnVivo.reconstruir(historia(eventos)), len(eventos)

    async def guardar(self, sesion_id: UUID, version: int, evento: EventoDeDominio) -> None:
        """Agrega el evento si el stream sigue teniendo `version` eventos.

        Si otro comando escribió primero, levanta `ConcurrenciaOptimistaError`; cada caso de uso
        lo traduce a su error de dominio.
        """
        await self._event_store.append(
            AGGREGATE_TYPE_SESION, sesion_id, version, [para_almacenar(evento)]
        )
