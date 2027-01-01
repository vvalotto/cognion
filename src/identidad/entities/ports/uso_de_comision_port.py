"""Puerto con el que Identidad averigua si una comisión tiene un trabajo práctico (`ADR-044` §6).

Los trabajos prácticos viven en otro contexto. Identidad declara lo que necesita saber y la conexión
(`frameworks/conexiones.py`) la contesta al armar la aplicación (`ADR-033`).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID


class UsoDeComisionPort(ABC):
    """Consulta sobre el uso de una comisión en los trabajos prácticos."""

    @abstractmethod
    async def tiene_trabajo_practico(self, comision_id: UUID) -> bool:
        """Si la comisión tiene un trabajo práctico aplicado."""
