"""Puerto con el que Banco averigua si una materia tiene trabajos prácticos (`ADR-044` §6).

Los trabajos prácticos viven en otro contexto. Banco declara lo que necesita saber y la conexión
(`frameworks/conexiones.py`) la contesta al armar la aplicación (`ADR-033`).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID


class UsoDeMateriaPort(ABC):
    """Consulta sobre el uso de una materia en los trabajos prácticos."""

    @abstractmethod
    async def tiene_trabajos_practicos(self, materia_id: UUID) -> bool:
        """Si la materia tiene algún trabajo práctico."""
