"""Puerto de persistencia del agregado `EvaluacionDeEntrega`."""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from src.trabajos_practicos.entities.evaluacion_de_entrega import (
    EvaluacionDeEntrega,
)
from src.trabajos_practicos.entities.historial_de_evaluacion import (
    RenglonDeEvaluacion,
)


class EvaluacionRepositoryPort(ABC):
    """Guarda y recupera evaluaciones enteras; una que no existe se entrega vacía."""

    @abstractmethod
    async def obtener(self, grupo_id: UUID, entrega_id: UUID) -> EvaluacionDeEntrega:
        """La evaluación de un grupo en una entrega."""

    @abstractmethod
    async def obtener_para_modificar(self, grupo_id: UUID, entrega_id: UUID) -> EvaluacionDeEntrega:
        """Como `obtener`, pero espera y bloquea a otro que la esté modificando (`ADR-044` §7)."""

    @abstractmethod
    async def listar(self, grupos: list[UUID], entrega_id: UUID) -> dict[UUID, EvaluacionDeEntrega]:
        """Las que existen de esos grupos en una entrega, por grupo."""

    @abstractmethod
    async def historial(self, grupo_id: UUID, entrega_id: UUID) -> list[RenglonDeEvaluacion]:
        """Qué cambió en una evaluación, en orden."""

    @abstractmethod
    async def guardar(self, evaluacion: EvaluacionDeEntrega) -> None:
        """Guarda la evaluación y pasa sus `renglones` al historial."""
