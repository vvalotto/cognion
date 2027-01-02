"""Puerto con el que Trabajos prácticos consulta las materias de Banco de Preguntas (`ADR-044`)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID


class MateriasPort(ABC):
    """Consultas sobre materias."""

    @abstractmethod
    async def nombre_de(self, materia_id: UUID) -> str | None:
        """El nombre de la materia, o `None` si no existe."""
