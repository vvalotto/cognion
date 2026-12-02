"""Interfaz pública de Actividad Evaluativa (`ADR-033`, `US-12.4.3`).

Lo único de este contexto que otros pueden importar. Entrega solo tipos propios y primitivos.
"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.actividad_evaluativa.frameworks.repositories.estudiante_evaluaciones_query_repository import (
    SQLAlchemyEstudianteEvaluacionesQueryRepository,
)


class EvaluacionesDeActividad:
    """Consultas sobre las evaluaciones de los estudiantes."""

    def __init__(self, session: AsyncSession) -> None:
        """Usa la sesión del consumidor."""
        self._consultas = SQLAlchemyEstudianteEvaluacionesQueryRepository(session)

    async def estudiante_tiene_evaluaciones(self, estudiante_id: UUID) -> bool:
        """Si el estudiante inició alguna vez una evaluación, en cualquier estado."""
        return await self._consultas.tiene_evaluaciones_iniciadas(estudiante_id)
