"""Value Object `PreguntaAsignada`, compartido por los agregados y sus eventos."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class PreguntaAsignada:
    """Una pregunta fijada al set de un estudiante — sin identidad propia (Value Object)."""

    pregunta_id: UUID
    orden: int
