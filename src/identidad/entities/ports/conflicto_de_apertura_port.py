"""Puerto para saber si abrir una comisión dejaría a alguien en dos (`US-13.3.3`)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from src.identidad.entities.conflicto_de_apertura import EstudianteEnOtraComision


class ConflictoDeAperturaPort(ABC):
    """Contrato para controlar a los inscriptos antes de abrir una comisión."""

    @abstractmethod
    async def bloquear_inscriptos(self, comision_id: UUID) -> None:
        """Bloquea hasta el fin de la transacción a los estudiantes con inscripción activa.

        Serializa el control con las inscripciones que esos estudiantes hagan a la vez.
        """

    @abstractmethod
    async def en_otra_abierta(
        self, comision_id: UUID, materia_id: UUID
    ) -> list[EstudianteEnOtraComision]:
        """Inscriptos que cursan la materia en otra comisión abierta y habilitada, por nombre."""
