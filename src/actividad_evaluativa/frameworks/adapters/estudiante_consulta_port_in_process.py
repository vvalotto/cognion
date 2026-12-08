"""Adaptador de `EstudianteConsultaPort` — llamada in-process a BC Identidad.

Usa solo la interfaz pública de Identidad (`ADR-033`, `US-12.4.2`), que recibe ya armada. Ya no
usa entidades ni repositorios de Identidad (`US-9.4.2`, `ADR-026`).
"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.actividad_evaluativa.entities.ports.estudiante_consulta_port import (
    DatosEstudiante,
    EstudianteConsultaPort,
)
from src.identidad.publico import CuentasDeIdentidad


class EstudianteConsultaPortInProcess(EstudianteConsultaPort):
    """Implementa `EstudianteConsultaPort` sobre la interfaz de cuentas de Identidad."""

    def __init__(self, cuentas: CuentasDeIdentidad) -> None:
        """Recibe la interfaz de cuentas de Identidad."""
        self._cuentas = cuentas

    async def existe(self, estudiante_id: UUID) -> bool:
        """Indica si `estudiante_id` es un `Usuario` existente con rol Estudiante."""
        return await self._cuentas.es_estudiante(estudiante_id)

    async def obtener_comision_id(self, estudiante_id: UUID) -> UUID | None:
        """Devuelve la comisión del estudiante, o `None` si no existe o no es Estudiante."""
        return await self._cuentas.comision_del_estudiante(estudiante_id)

    async def comision_esta_cerrada(self, estudiante_id: UUID) -> bool:
        """Indica si la comisión del Estudiante está cerrada (`US-MF-04a`)."""
        return await self._cuentas.comision_esta_cerrada(estudiante_id)

    async def obtener_nombres(self, ids: list[UUID]) -> dict[UUID, str]:
        """Resuelve `nombre` para `ids` en una sola consulta por lote (`US-6.3.1`)."""
        return await self._cuentas.nombres(ids)

    async def obtener_datos(self, estudiante_id: UUID) -> DatosEstudiante | None:
        """Devuelve nombre, email y comisión del Estudiante (`US-MF-03`), o `None` si no existe."""
        cuenta = await self._cuentas.datos_de(estudiante_id)
        if cuenta is None:
            return None
        return DatosEstudiante(cuenta.nombre, cuenta.email, cuenta.comision_id)


def crear_adaptador_de_estudiantes(session: AsyncSession) -> EstudianteConsultaPortInProcess:
    """Arma el adaptador con la interfaz de Identidad sobre `session`."""
    return EstudianteConsultaPortInProcess(CuentasDeIdentidad(session))
