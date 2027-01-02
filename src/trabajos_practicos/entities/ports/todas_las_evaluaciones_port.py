"""Puerto para leer de una vez todo lo evaluado, que es lo que necesita la nota final."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Collection
from uuid import UUID

from src.trabajos_practicos.entities.evaluacion_de_entrega import EvaluacionDeEntrega


class TodasLasEvaluacionesPort(ABC):
    """Solo lee; para modificar está `EvaluacionRepositoryPort`."""

    @abstractmethod
    async def de_los_grupos(self, grupos: Collection[UUID]) -> list[EvaluacionDeEntrega]:
        """Las que existen de esos grupos, en todas sus entregas."""
