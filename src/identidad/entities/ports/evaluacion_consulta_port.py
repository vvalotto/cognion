"""Puerto de consulta de `Evaluacion`, dueña de BC Actividad Evaluativa.

Comunicación entre BCs solo por puertos definidos en `entities/ports/` (CLAUDE.md) — este
puerto evita que Identidad importe directamente ningún módulo de `src/actividad_evaluativa/`.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class TrabajoEnCurso:
    """Lo que una comisión todavía tiene sin terminar (`US-MF-04a`)."""

    evaluaciones: int
    sesiones: int
    actividades: int
    """Actividades de la comisión abiertas o programadas (`US-RT-03`)."""

    @property
    def hay(self) -> bool:
        """Si queda algo sin terminar, de cualquiera de los tres tipos."""
        return self.evaluaciones > 0 or self.sesiones > 0 or self.actividades > 0


class EvaluacionConsultaPort(ABC):
    """Operaciones de consulta requeridas sobre `Evaluacion` de BC Actividad Evaluativa."""

    @abstractmethod
    async def tiene_evaluaciones(self, estudiante_id: UUID) -> bool:
        """Indica si el estudiante inició alguna vez una evaluación (cualquier estado)."""

    @abstractmethod
    async def tiene_participaciones_en_vivo(self, estudiante_id: UUID) -> bool:
        """Indica si el estudiante figura en el ranking de alguna sesión en vivo (`US-RT-05`)."""

    @abstractmethod
    async def comision_tiene_actividad(self, comision_id: UUID, materia_id: UUID) -> bool:
        """Indica si la comisión tiene alguna actividad o sesión en vivo, en cualquier estado.

        Las eliminadas no cuentan (`US-RT-05`).
        """

    @abstractmethod
    async def titulos_sin_terminar(
        self, estudiante_id: UUID, comision_id: UUID, materia_id: UUID
    ) -> list[str]:
        """Actividades de la comisión en las que el estudiante empezó y no terminó (`US-13.2.3`)."""

    @abstractmethod
    async def trabajo_en_curso(
        self, comision_id: UUID, materia_id: UUID, estudiantes_ids: list[UUID], ahora: datetime
    ) -> TrabajoEnCurso:
        """Cuenta evaluaciones en curso o suspendidas de esos estudiantes, sesiones y actividades.

        Las sesiones son las de la comisión, en espera o en curso (`US-MF-04a`). Las actividades son
        las de la comisión abiertas o programadas a `ahora` (`US-RT-03`).
        """
