"""Adaptador de `ComisionConsultaPort` — llamada in-process a BC Identidad (`US-4.2.2`).

Usa solo la interfaz pública de Identidad (`ADR-033`, `US-12.4.2`), que recibe ya armada.
"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.analytics.entities.ports.comision_consulta_port import (
    CierreDeComision,
    ComisionConsultaPort,
    ComisionResumen,
    EstudianteResumen,
)
from src.identidad.publico import ComisionesDeIdentidad


class ComisionConsultaPortInProcess(ComisionConsultaPort):
    """Implementa `ComisionConsultaPort` sobre la interfaz de comisiones de Identidad."""

    def __init__(self, comisiones: ComisionesDeIdentidad) -> None:
        """Recibe la interfaz de comisiones de Identidad."""
        self._comisiones = comisiones

    async def listar_comisiones_por_materia(self, materia_id: UUID) -> list[ComisionResumen]:
        """Lista las comisiones de una materia, mapeadas al DTO propio de Analytics."""
        comisiones = await self._comisiones.de_la_materia(materia_id)
        return [ComisionResumen(id=c.id, horario=c.horario) for c in comisiones]

    async def listar_estudiantes(self, comision_id: UUID) -> list[EstudianteResumen]:
        """Lista los estudiantes de una comisión, mapeados al DTO propio de Analytics."""
        estudiantes = await self._comisiones.estudiantes_de(comision_id)
        return [EstudianteResumen(id=e.id, nombre=e.nombre) for e in estudiantes]

    async def esta_asignado_a_materia(self, docente_id: UUID, materia_id: UUID) -> bool:
        """Ver `ComisionConsultaPort.esta_asignado_a_materia` (`US-ADJ-57`)."""
        return await self._comisiones.docente_esta_en_materia(docente_id, materia_id)

    async def esta_asignado_a_comision(self, docente_id: UUID, comision_id: UUID) -> bool:
        """Ver `ComisionConsultaPort.esta_asignado_a_comision` (`US-ADJ-57`)."""
        return await self._comisiones.docente_esta_en_comision(docente_id, comision_id)

    async def comisiones_del_docente(self, docente_id: UUID, materia_id: UUID) -> frozenset[UUID]:
        """Ver `ComisionConsultaPort.comisiones_del_docente` (`US-13.1.2`)."""
        return await self._comisiones.comisiones_del_docente(docente_id, materia_id)

    async def estudiante_estuvo_en(self, estudiante_id: UUID, comision_id: UUID) -> bool:
        """Ver `ComisionConsultaPort.estudiante_estuvo_en` (`US-13.1.2`)."""
        return await self._comisiones.estudiante_estuvo_en(estudiante_id, comision_id)

    async def obtener_cierre(self, comision_id: UUID) -> CierreDeComision | None:
        """Ver `ComisionConsultaPort.obtener_cierre` (`US-MF-04b`)."""
        cierre = await self._comisiones.cierre_de(comision_id)
        if cierre is None:
            return None
        return CierreDeComision(
            comision_id=cierre.comision_id,
            materia_id=cierre.materia_id,
            horario=cierre.horario,
            cerrada_en=cierre.cerrada_en,
            cerrada_por_nombre=cierre.cerrada_por_nombre,
        )


def crear_adaptador_de_comisiones(session: AsyncSession) -> ComisionConsultaPortInProcess:
    """Arma el adaptador con la interfaz de Identidad sobre `session`."""
    return ComisionConsultaPortInProcess(ComisionesDeIdentidad(session))
