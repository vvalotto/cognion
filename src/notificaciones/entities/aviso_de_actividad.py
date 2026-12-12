"""Aviso de una actividad evaluativa a sus estudiantes (`US-RT-06`)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from uuid import UUID


class TipoDeAviso(StrEnum):
    """Qué le pasó a la actividad."""

    APERTURA = "apertura"
    CIERRE = "cierre"
    ELIMINACION = "eliminacion"


@dataclass(frozen=True)
class AvisoDeActividad:
    """Lo que hace falta para avisar una actividad: a quién, de qué y, en la apertura, cuándo.

    `comisiones_ids` vacío significa todas las comisiones activas de la materia.
    """

    tipo: TipoDeAviso
    actividad_id: UUID
    materia_id: UUID
    materia_nombre: str
    titulo: str
    comisiones_ids: list[UUID] = field(default_factory=list)
    fecha_apertura: datetime | None = None
    fecha_cierre: datetime | None = None

    @property
    def descripcion(self) -> str:
        """Cómo se nombra en un log: el tipo y la actividad."""
        return f"{self.tipo} de la actividad {self.actividad_id}"
