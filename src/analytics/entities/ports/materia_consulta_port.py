"""Puerto de consulta del nombre de una materia, dueña de BC Banco de Preguntas (`US-MF-04b`)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID


class MateriaConsultaPort(ABC):
    """Lectura del nombre de la materia para el encabezado del reporte."""

    @abstractmethod
    async def nombre_de(self, materia_id: UUID) -> str | None:
        """Nombre de la materia, o `None` si no existe."""
        ...
