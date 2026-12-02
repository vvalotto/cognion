"""Adaptador de `EstudianteConsultaPort` — llamada in-process a BC Identidad (`US-4.2.1`).

Usa solo la interfaz pública de Identidad (`ADR-033`, `US-12.4.2`), que recibe ya armada.
"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.analytics.entities.ports.estudiante_consulta_port import EstudianteConsultaPort
from src.identidad.publico import CuentasDeIdentidad


class EstudianteConsultaPortInProcess(EstudianteConsultaPort):
    """Implementa `EstudianteConsultaPort` sobre la interfaz de cuentas de Identidad."""

    def __init__(self, cuentas: CuentasDeIdentidad) -> None:
        """Recibe la interfaz de cuentas de Identidad."""
        self._cuentas = cuentas

    async def existe(self, estudiante_id: UUID) -> bool:
        """Indica si `estudiante_id` es un `Usuario` existente con rol Estudiante."""
        return await self._cuentas.es_estudiante(estudiante_id)


def crear_adaptador_de_estudiantes(session: AsyncSession) -> EstudianteConsultaPortInProcess:
    """Arma el adaptador con la interfaz de Identidad sobre `session`."""
    return EstudianteConsultaPortInProcess(CuentasDeIdentidad(session))
