"""Puerto de persistencia de las inscripciones de estudiantes en comisiones."""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from src.identidad.entities.inscripcion import Inscripcion


class InscripcionRepositoryPort(ABC):
    """Contrato para leer y guardar inscripciones."""

    @abstractmethod
    async def bloquear_estudiante(self, estudiante_id: UUID) -> bool:
        """Bloquea al estudiante hasta el fin de la transacción; `False` si no existe.

        Serializa las operaciones sobre sus inscripciones: la regla de una comisión abierta por
        materia se valida leyendo y escribiendo después.
        """

    @abstractmethod
    async def obtener(self, estudiante_id: UUID, comision_id: UUID) -> Inscripcion | None:
        """La inscripción del par, activa o de baja; `None` si nunca existió."""

    @abstractmethod
    async def cursa_materia(self, estudiante_id: UUID, materia_id: UUID) -> bool:
        """Si tiene una inscripción activa en una comisión abierta y habilitada de la materia."""

    @abstractmethod
    async def comision_que_cursa(self, estudiante_id: UUID, materia_id: UUID) -> UUID | None:
        """La comisión abierta y habilitada de la materia en la que está; `None` si no la cursa."""

    @abstractmethod
    async def guardar(self, inscripcion: Inscripcion) -> None:
        """Crea la inscripción del par o actualiza la existente; no confirma."""

    @abstractmethod
    async def materias_activas(self, estudiante_id: UUID) -> list[UUID]:
        """Materias en las que tiene alguna inscripción activa, sin repetir."""
