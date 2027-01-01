"""Puerto con el que Trabajos prácticos consulta quiénes están en una comisión (`ADR-044`)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from src.trabajos_practicos.entities.participantes import Participantes


class ParticipantesPort(ABC):
    """Consulta de los estudiantes y docentes de una comisión."""

    @abstractmethod
    async def de_la_comision(self, comision_id: UUID) -> Participantes:
        """Los estudiantes con la inscripción activa y los docentes asignados."""
