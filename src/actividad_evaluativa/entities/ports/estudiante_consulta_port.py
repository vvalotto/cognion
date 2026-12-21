"""Puerto de consulta de `Usuario` con rol Estudiante, dueño de BC Identidad.

Comunicación entre BCs solo por puertos definidos en `entities/ports/` (CLAUDE.md) — este
puerto evita que Actividad Evaluativa importe directamente ningún módulo de `src/identidad/`.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import UUID

from src.actividad_evaluativa.entities.inscripciones_del_estudiante import (
    InscripcionesDelEstudiante,
)


@dataclass(frozen=True)
class DatosEstudiante:
    """Lo que Actividad Evaluativa necesita saber de un Estudiante para identificarlo."""

    nombre: str
    email: str


class EstudianteConsultaPort(ABC):
    """Operación de consulta requerida sobre `Usuario` de BC Identidad."""

    @abstractmethod
    async def existe(self, estudiante_id: UUID) -> bool:
        """Indica si `estudiante_id` corresponde a un `Usuario` existente con rol Estudiante."""

    @abstractmethod
    async def inscripciones(self, estudiante_id: UUID) -> InscripcionesDelEstudiante:
        """Las inscripciones del Estudiante, activas y de baja; vacías si no tiene ninguna."""

    @abstractmethod
    async def obtener_nombres(self, ids: list[UUID]) -> dict[UUID, str]:
        """Devuelve `{estudiante_id: nombre}` para los ids resolubles, en una sola consulta.

        Los ids sin cuenta resoluble simplemente no aparecen en el dict devuelto — quien llama
        decide el texto de reemplazo (`US-6.3.1`, mismo criterio best-effort que el resto del
        canal en vivo).
        """

    @abstractmethod
    async def obtener_datos(self, estudiante_id: UUID) -> DatosEstudiante | None:
        """Devuelve nombre y email del Estudiante, o `None` si no existe (`US-MF-03`)."""
