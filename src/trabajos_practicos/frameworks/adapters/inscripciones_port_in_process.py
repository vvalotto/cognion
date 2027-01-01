"""Adaptador de `InscripcionesPort` — llamada in-process a Identidad por su interfaz pública."""

from __future__ import annotations

from uuid import UUID

from src.identidad.publico import CuentasDeIdentidad
from src.trabajos_practicos.entities.ports.inscripciones_port import InscripcionesPort


class InscripcionesPortInProcess(InscripcionesPort):
    """Implementa `InscripcionesPort` sobre la interfaz de cuentas de Identidad."""

    def __init__(self, cuentas: CuentasDeIdentidad) -> None:
        """Recibe la interfaz de cuentas de Identidad."""
        self._cuentas = cuentas

    async def comisiones_de(self, estudiante_id: UUID) -> list[UUID]:
        """Ver `InscripcionesPort.comisiones_de`."""
        inscripciones = await self._cuentas.inscripciones_de(estudiante_id)
        activas = [i for i in inscripciones if i.activa]
        return [i.comision_id for i in sorted(activas, key=lambda i: not i.abierta)]
