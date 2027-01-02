"""Adaptador de `ComisionesPort` — llamada in-process a Identidad por su interfaz pública."""

from __future__ import annotations

from uuid import UUID

from src.identidad.publico import ComisionesDeIdentidad, EstadoDeComisiones
from src.trabajos_practicos.entities.ports.comisiones_port import ComisionesPort, DatosDeComision


class ComisionesPortInProcess(ComisionesPort):
    """Implementa `ComisionesPort` sobre la interfaz de comisiones de Identidad."""

    def __init__(self, comisiones: ComisionesDeIdentidad, estados: EstadoDeComisiones) -> None:
        """Recibe las interfaces de comisiones y de su estado de Identidad."""
        self._estados = estados
        self._comisiones = comisiones

    async def obtener(self, comision_id: UUID) -> DatosDeComision | None:
        """Ver `ComisionesPort.obtener`."""
        comision = await self._estados.obtener(comision_id)
        if comision is None:
            return None
        return DatosDeComision(
            id=comision.comision_id,
            materia_id=comision.materia_id,
            horario=comision.horario,
            abierta=comision.activa and not comision.cerrada,
        )

    async def es_docente_de_la_comision(self, docente_id: UUID, comision_id: UUID) -> bool:
        """Ver `ComisionesPort.es_docente_de_la_comision`."""
        return await self._comisiones.docente_esta_en_comision(docente_id, comision_id)

    async def es_docente_de_la_materia(self, docente_id: UUID, materia_id: UUID) -> bool:
        """Ver `ComisionesPort.es_docente_de_la_materia`."""
        return await self._comisiones.docente_esta_en_materia(docente_id, materia_id)
