"""Puerto de consulta (CQRS) para el listado de `ActividadEvaluativaPeriodoAbierto` (`US-3.4.2`).

Separado del event store (append/replay por stream) porque acá la operación es una consulta
transversal a las actividades de una materia, no la reconstrucción de un único stream — mismo
criterio de separación command/query ya aplicado en `EvaluacionActivaQueryPort` (`US-3.2.4`) y
`CuentaQueryPort` (Incremento 2).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class ActividadResumen:
    """Resumen de una `ActividadEvaluativaPeriodoAbierto` para el listado por materia."""

    id: UUID
    materia_id: UUID
    titulo: str
    fecha_apertura: datetime
    fecha_cierre: datetime
    cantidad_preguntas: int
    cantidad_intentos_permitidos: int
    cerrada_manualmente: bool
    """Distingue "cerrada por fecha vencida" de "cerrada manualmente" — el detalle de una
    actividad (`US-3.4.4`) condiciona a este campo, no al `estado` derivado, la visibilidad de
    "Extender plazo" / "Cerrar actividad ahora"."""
    cantidad_evaluaciones_activas: int
    cantidad_evaluaciones_finalizadas: int
    comisiones_ids: frozenset[UUID] = field(default_factory=frozenset)
    """Vacío = visible para todas las Comisiones de la Materia."""
    unidad_tematica: str | None = None
    """`None` = las preguntas salen de cualquier unidad temática del banco de la Materia."""
    tema: str | None = None
    """`None` = las preguntas salen de cualquier tema del banco de la Materia."""

    def cerrada(self, ahora: datetime) -> bool:
        """Cerrada a mano o con la fecha de cierre ya vencida; si no, puede iniciarse (`US-RT-01`)."""
        return self.cerrada_manualmente or self.fecha_cierre <= ahora


class ActividadQueryPort(ABC):
    """Consulta de solo lectura sobre las actividades de una materia."""

    @abstractmethod
    async def listar_por_materia(self, materia_id: UUID) -> list[ActividadResumen]:
        """Devuelve el resumen de cada actividad de `materia_id`.

        Lista vacía si la materia no tiene actividades (o no existe — esta consulta no valida
        que `materia_id` corresponda a una `Materia` real, semántica de lectura).
        """

    @abstractmethod
    async def obtener(self, actividad_id: UUID) -> ActividadResumen | None:
        """Devuelve el resumen de `actividad_id`, o `None` si no existe (`US-3.4.4`)."""
