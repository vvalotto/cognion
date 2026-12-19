"""Puerto de lectura de las cursadas anteriores de un estudiante (`US-13.2.3`)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID


class MotivoDeCursadaAnterior(StrEnum):
    """Por qué una inscripción ya no es una cursada en curso."""

    CERRADA = "cerrada"
    LA_DEJASTE = "la_dejaste"
    DE_BAJA = "de_baja"


@dataclass(frozen=True)
class CursadaAnterior:
    """Una inscripción dada de baja, o en una comisión que ya no está abierta."""

    id: UUID
    materia_id: UUID
    horario: str
    docentes: tuple[str, ...]
    motivo: MotivoDeCursadaAnterior
    fecha: datetime | None


class CursadasAnterioresPort(ABC):
    """Lectura de las cursadas anteriores de un estudiante."""

    @abstractmethod
    async def listar(self, estudiante_id: UUID) -> list[CursadaAnterior]:
        """De la más reciente a la más antigua; al final, las que no tienen fecha."""
