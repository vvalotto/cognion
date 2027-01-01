"""Puerto con el que Trabajos prácticos consulta las comisiones de Identidad (`ADR-044`)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import UUID

from src.trabajos_practicos.entities.errors import ComisionDeOtraMateria, ComisionNoAdmiteCambios


@dataclass(frozen=True)
class DatosDeComision:
    """Lo que este contexto necesita de una comisión; `abierta` es activa y sin cerrar."""

    id: UUID
    materia_id: UUID
    horario: str
    abierta: bool

    def exigir_que_admita_cambios(self, materia_id: UUID) -> None:
        """Levanta si no es de esa materia, o si está cerrada o deshabilitada."""
        if self.materia_id != materia_id:
            raise ComisionDeOtraMateria()
        if not self.abierta:
            raise ComisionNoAdmiteCambios()


class ComisionesPort(ABC):
    """Consultas sobre comisiones y sus docentes."""

    @abstractmethod
    async def obtener(self, comision_id: UUID) -> DatosDeComision | None:
        """La comisión, aunque esté cerrada o deshabilitada; `None` si no existe."""

    @abstractmethod
    async def es_docente_de_la_comision(self, docente_id: UUID, comision_id: UUID) -> bool:
        """Si el docente está asignado a esa comisión."""

    @abstractmethod
    async def es_docente_de_la_materia(self, docente_id: UUID, materia_id: UUID) -> bool:
        """Si el docente tiene al menos una comisión asignada en la materia."""
