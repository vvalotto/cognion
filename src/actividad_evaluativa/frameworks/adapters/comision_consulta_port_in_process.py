"""Adaptador de `ComisionConsultaPort` — llamada in-process a BC Identidad (`US-6.1.1`).

Usa solo la interfaz pública de Identidad (`ADR-033`, `US-12.4.2`), que recibe ya armada.
`esta_asignado_a_materia`/`esta_asignado_a_comision` (`US-ADJ-57`) delegan en ella, sin duplicar la
query de pertenencia en cada contexto consumidor.
"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.actividad_evaluativa.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.identidad.publico import ComisionesDeIdentidad


class ComisionConsultaPortInProcess(ComisionConsultaPort):
    """Implementa `ComisionConsultaPort` sobre la interfaz de comisiones de Identidad."""

    def __init__(self, comisiones: ComisionesDeIdentidad) -> None:
        """Recibe la interfaz de comisiones de Identidad."""
        self._comisiones = comisiones

    async def obtener_materia_id(self, comision_id: UUID) -> UUID | None:
        """Devuelve el `materia_id` de la Comisión, o `None` si no existe."""
        return await self._comisiones.materia_de(comision_id)

    async def esta_asignado_a_materia(self, docente_id: UUID, materia_id: UUID) -> bool:
        """Ver `ComisionConsultaPort.esta_asignado_a_materia`."""
        return await self._comisiones.docente_esta_en_materia(docente_id, materia_id)

    async def esta_asignado_a_comision(self, docente_id: UUID, comision_id: UUID) -> bool:
        """Ver `ComisionConsultaPort.esta_asignado_a_comision`."""
        return await self._comisiones.docente_esta_en_comision(docente_id, comision_id)

    async def obtener_horario(self, comision_id: UUID) -> str | None:
        """Devuelve el horario de la Comisión (`US-MF-03`), o `None` si no existe."""
        return await self._comisiones.horario_de(comision_id)

    async def esta_cerrada(self, comision_id: UUID) -> bool:
        """Ver `ComisionConsultaPort.esta_cerrada`."""
        return await self._comisiones.esta_cerrada(comision_id)


def crear_adaptador_de_comisiones(session: AsyncSession) -> ComisionConsultaPortInProcess:
    """Arma el adaptador con la interfaz de Identidad sobre `session`."""
    return ComisionConsultaPortInProcess(ComisionesDeIdentidad(session))
