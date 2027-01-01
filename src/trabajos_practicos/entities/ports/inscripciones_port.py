"""Puerto con el que Trabajos prácticos consulta qué cursa un estudiante (`ADR-044`)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID


class InscripcionesPort(ABC):
    """Consulta de las inscripciones de un estudiante."""

    @abstractmethod
    async def comisiones_de(self, estudiante_id: UUID) -> list[UUID]:
        """Las comisiones donde tiene la inscripción activa: primero las abiertas."""
