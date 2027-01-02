"""Puerto con el que Identidad averigua qué usan los trabajos prácticos (`ADR-044` §6).

Los trabajos prácticos viven en otro contexto. Identidad declara lo que necesita saber y la conexión
(`frameworks/conexiones.py`) la contesta al armar la aplicación (`ADR-033`).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID


class UsoEnTrabajosPort(ABC):
    """Consulta sobre las comisiones y las cuentas que figuran en los trabajos prácticos."""

    @abstractmethod
    async def tiene_trabajo_practico(self, comision_id: UUID) -> bool:
        """Si la comisión tiene un trabajo práctico aplicado."""

    @abstractmethod
    async def cuenta_figura(self, usuario_id: UUID) -> bool:
        """Si la cuenta, de un estudiante o de un docente, figura en algún trabajo práctico."""
