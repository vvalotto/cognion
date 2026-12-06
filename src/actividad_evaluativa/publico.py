"""Interfaz pública de Actividad Evaluativa (`ADR-033`, `US-12.4.3`).

Lo único de este contexto que otros pueden importar. Entrega solo tipos propios y primitivos.
"""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo import EstadoSesionEnVivo
from src.actividad_evaluativa.frameworks.repositories.estudiante_evaluaciones_query_repository import (
    SQLAlchemyEstudianteEvaluacionesQueryRepository,
)
from src.actividad_evaluativa.frameworks.repositories.evaluacion_activa_query_repository import (
    SQLAlchemyEvaluacionActivaQueryRepository,
)
from src.actividad_evaluativa.frameworks.repositories.sesiones_en_vivo_query_repository import (
    SQLAlchemySesionesEnVivoQueryRepository,
)


@dataclass(frozen=True)
class TrabajoEnCursoPublicado:
    """Evaluaciones y sesiones en vivo que todavía no terminaron (`US-MF-04a`)."""

    evaluaciones: int
    sesiones: int


class EvaluacionesDeActividad:
    """Consultas sobre las evaluaciones de los estudiantes."""

    def __init__(self, session: AsyncSession) -> None:
        """Usa la sesión del consumidor."""
        self._consultas = SQLAlchemyEstudianteEvaluacionesQueryRepository(session)
        self._activas = SQLAlchemyEvaluacionActivaQueryRepository(session)
        self._sesiones = SQLAlchemySesionesEnVivoQueryRepository(session)

    async def estudiante_tiene_evaluaciones(self, estudiante_id: UUID) -> bool:
        """Si el estudiante inició alguna vez una evaluación, en cualquier estado."""
        return await self._consultas.tiene_evaluaciones_iniciadas(estudiante_id)

    async def trabajo_en_curso(
        self, comision_id: UUID, estudiantes_ids: list[UUID]
    ) -> TrabajoEnCursoPublicado:
        """Cuenta lo que una comisión tiene sin terminar (`US-MF-04a`).

        Evaluaciones en curso o suspendidas de esos estudiantes, y sesiones en vivo de la comisión
        en espera o en curso.
        """
        estudiantes = set(estudiantes_ids)
        evaluaciones = [
            e for e in await self._activas.listar_no_finalizadas() if e.estudiante_id in estudiantes
        ]
        sesiones = await self._sesiones.listar(
            comision_id, [EstadoSesionEnVivo.EN_ESPERA, EstadoSesionEnVivo.EN_CURSO]
        )
        return TrabajoEnCursoPublicado(len(evaluaciones), len(sesiones))
