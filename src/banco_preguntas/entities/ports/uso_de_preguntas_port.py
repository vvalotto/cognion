"""Puerto con el que Banco de Preguntas averigua qué usa sus preguntas (`US-RT-01`).

Lo que usa una pregunta vive en Actividad Evaluativa. Banco declara lo que necesita saber y la
conexión (`frameworks/conexiones.py`) la contesta al armar la aplicación (`ADR-033`).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class ActividadQueSortea:
    """Una actividad de período abierto que todavía puede iniciarse y sortea preguntas del banco.

    `unidad_tematica` y `tema` en `None` significan «cualquiera» (todo el banco de la materia).
    """

    titulo: str
    cantidad_preguntas: int
    unidad_tematica: str | None
    tema: str | None


@dataclass(frozen=True)
class SesionEnVivoSinTerminar:
    """Una sesión en vivo en espera o en curso (no tienen nombre: se la identifica por su fecha)."""

    creada_en: datetime


class UsoDePreguntasPort(ABC):
    """Consultas sobre quién usa las preguntas de una materia."""

    @abstractmethod
    async def actividades_que_pueden_iniciarse(self, materia_id: UUID) -> list[ActividadQueSortea]:
        """Actividades de la materia programadas o abiertas (no cerradas, vencidas ni eliminadas)."""

    @abstractmethod
    async def sesiones_sin_terminar_con(self, pregunta_id: UUID) -> list[SesionEnVivoSinTerminar]:
        """Sesiones en vivo en espera o en curso que tienen la pregunta en su conjunto."""
