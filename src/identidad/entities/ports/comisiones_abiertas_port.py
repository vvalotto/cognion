"""Puerto de lectura de las comisiones abiertas, vistas por un estudiante (`US-13.2.2`)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class ComisionAbierta:
    """Una comisión abierta y habilitada, con sus docentes y si el estudiante está en ella."""

    id: UUID
    materia_id: UUID
    horario: str
    docentes: tuple[str, ...]
    inscripto: bool


class ComisionesAbiertasPort(ABC):
    """Lectura de las comisiones abiertas y habilitadas, de todas las materias."""

    @abstractmethod
    async def listar(self, estudiante_id: UUID) -> list[ComisionAbierta]:
        """Todas las comisiones abiertas y habilitadas, marcando aquellas en las que está."""
