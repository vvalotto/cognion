"""Adaptador de `ParticipantesPort` — llamada in-process a Identidad por su interfaz pública."""

from __future__ import annotations

from collections.abc import Collection
from uuid import UUID

from src.identidad.publico import CuentasDeIdentidad, ParticipantesDeComision
from src.trabajos_practicos.entities.participantes import Participantes
from src.trabajos_practicos.entities.ports.participantes_port import ParticipantesPort


class ParticipantesPortInProcess(ParticipantesPort):
    """Implementa `ParticipantesPort` sobre la interfaz de participantes de Identidad."""

    def __init__(self, participantes: ParticipantesDeComision, cuentas: CuentasDeIdentidad) -> None:
        """Recibe las interfaces de participantes y de cuentas de Identidad."""
        self._participantes = participantes
        self._cuentas = cuentas

    async def de_la_comision(self, comision_id: UUID) -> Participantes:
        """Ver `ParticipantesPort.de_la_comision`."""
        return Participantes(
            estudiantes={
                e.id: e.nombre for e in await self._participantes.estudiantes(comision_id)
            },
            docentes={d.id: d.nombre for d in await self._participantes.docentes(comision_id)},
        )

    async def nombres(self, cuentas: Collection[UUID]) -> dict[UUID, str]:
        """Ver `ParticipantesPort.nombres`."""
        return await self._cuentas.nombres(list(cuentas))
