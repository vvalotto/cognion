"""Puerto de persistencia del agregado `EvaluacionFinal`."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Collection
from dataclasses import dataclass
from uuid import UUID

from src.trabajos_practicos.entities.evaluacion_final import EvaluacionFinal, RenglonFinal


@dataclass(frozen=True)
class GrupoConFinalCerrada:
    """Un grupo con la nota final cerrada, y de qué comisión es."""

    grupo_id: UUID
    numero: int
    comision_id: UUID


class FinalRepositoryPort(ABC):
    """Guarda y recupera evaluaciones finales enteras; una que no existe se entrega vacía."""

    @abstractmethod
    async def listar(self, grupos: Collection[UUID]) -> dict[UUID, EvaluacionFinal]:
        """La de cada uno de esos grupos."""

    @abstractmethod
    async def obtener_para_modificar(self, grupo_id: UUID) -> EvaluacionFinal:
        """La de un grupo; espera y bloquea a otro que la esté modificando (`ADR-044` §7)."""

    @abstractmethod
    async def cerradas(self, trabajo_id: UUID) -> list[GrupoConFinalCerrada]:
        """Los grupos del trabajo con la nota final cerrada, en todas sus comisiones."""

    @abstractmethod
    async def historial(self, grupo_id: UUID) -> list[RenglonFinal]:
        """Qué cambió en la de un grupo, en orden."""

    @abstractmethod
    async def guardar(self, final: EvaluacionFinal) -> None:
        """Guarda la evaluación final y pasa sus `renglones` al historial."""
