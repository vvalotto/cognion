"""Adaptador de `ComisionConsultaPort` — llamada in-process a BC Identidad.

Usa solo la interfaz pública de Identidad (`ADR-033`, `US-12.4.2`), que recibe ya armada.
`esta_asignado_a_materia` (`US-ADJ-57`) y `tiene_comisiones` (`US-9.4.1`, `ADR-026`) delegan en
ella: este adaptador no lee modelos ORM de Identidad.
"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.banco_preguntas.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.identidad.publico import ComisionesDeIdentidad


class ComisionConsultaPortInProcess(ComisionConsultaPort):
    """Implementa `ComisionConsultaPort` sobre la interfaz de comisiones de Identidad."""

    def __init__(self, comisiones: ComisionesDeIdentidad) -> None:
        """Recibe la interfaz de comisiones de Identidad."""
        self._comisiones = comisiones

    async def tiene_comisiones(self, materia_id: UUID) -> bool:
        """Indica si existe alguna comisión (activa o no) que referencie esta materia."""
        return await self._comisiones.materia_tiene_comisiones(materia_id)

    async def esta_asignado_a_materia(self, docente_id: UUID, materia_id: UUID) -> bool:
        """Ver `ComisionConsultaPort.esta_asignado_a_materia`."""
        return await self._comisiones.docente_esta_en_materia(docente_id, materia_id)


def crear_adaptador_de_comisiones(session: AsyncSession) -> ComisionConsultaPortInProcess:
    """Arma el adaptador con la interfaz de Identidad sobre `session`."""
    return ComisionConsultaPortInProcess(ComisionesDeIdentidad(session))
