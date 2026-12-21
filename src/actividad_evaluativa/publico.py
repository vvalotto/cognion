"""Interfaz pública de Actividad Evaluativa (`ADR-033`, `US-12.4.3`).

Lo único de este contexto que otros pueden importar. Entrega solo tipos propios y primitivos.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo import EstadoSesionEnVivo
from src.actividad_evaluativa.frameworks.repositories.actividad_query_repository import (
    SQLAlchemyActividadQueryRepository,
)
from src.actividad_evaluativa.frameworks.repositories.estudiante_evaluaciones_query_repository import (  # noqa: E501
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
    actividades: int
    """Actividades de la comisión que siguen abiertas o programadas (`US-RT-03`)."""


class EvaluacionesDeActividad:
    """Consultas sobre las evaluaciones de los estudiantes."""

    def __init__(self, session: AsyncSession) -> None:
        """Usa la sesión del consumidor."""
        self._consultas = SQLAlchemyEstudianteEvaluacionesQueryRepository(session)
        self._activas = SQLAlchemyEvaluacionActivaQueryRepository(session)
        self._sesiones = SQLAlchemySesionesEnVivoQueryRepository(session)
        self._actividades = SQLAlchemyActividadQueryRepository(session)

    async def estudiante_tiene_evaluaciones(self, estudiante_id: UUID) -> bool:
        """Si el estudiante inició alguna vez una evaluación, en cualquier estado."""
        return await self._consultas.tiene_evaluaciones_iniciadas(estudiante_id)

    async def estudiante_participo_en_vivo(self, estudiante_id: UUID) -> bool:
        """Si el estudiante figura en el ranking de alguna sesión en vivo (`US-RT-05`)."""
        return await self._consultas.tiene_participaciones_en_vivo(estudiante_id)

    async def comision_tiene_actividad(self, comision_id: UUID, materia_id: UUID) -> bool:
        """Si la comisión tiene alguna actividad o sesión en vivo, en cualquier estado (`US-RT-05`).

        Las eliminadas no cuentan. Sirve para no borrar una comisión que algo todavía referencia.
        """
        sesiones = await self._sesiones.listar(comision_id, list(EstadoSesionEnVivo))
        if sesiones:
            return True
        actividades = await self._actividades.listar_por_materia(materia_id)
        return any(comision_id in a.comisiones_ids for a in actividades)

    async def titulos_sin_terminar(
        self, estudiante_id: UUID, comision_id: UUID, materia_id: UUID
    ) -> list[str]:
        """Títulos de las actividades de la comisión que el estudiante dejó a medias (`US-13.2.3`).

        Cuenta las evaluaciones en curso y las suspendidas.
        """
        empezadas = {
            e.actividad_id
            for e in await self._activas.listar_no_finalizadas()
            if e.estudiante_id == estudiante_id
        }
        if not empezadas:
            return []
        return sorted(
            a.titulo
            for a in await self._actividades.listar_por_materia(materia_id)
            if a.id in empezadas and comision_id in a.comisiones_ids
        )

    async def trabajo_en_curso(
        self, comision_id: UUID, materia_id: UUID, estudiantes_ids: list[UUID], ahora: datetime
    ) -> TrabajoEnCursoPublicado:
        """Cuenta lo que una comisión tiene sin terminar (`US-MF-04a`, `US-RT-03`).

        Evaluaciones en curso o suspendidas de esos estudiantes, sesiones en vivo de la comisión
        en espera o en curso y actividades de la comisión abiertas o programadas a `ahora`.
        """
        estudiantes = set(estudiantes_ids)
        evaluaciones = [
            e for e in await self._activas.listar_no_finalizadas() if e.estudiante_id in estudiantes
        ]
        sesiones = await self._sesiones.listar(
            comision_id, [EstadoSesionEnVivo.EN_ESPERA, EstadoSesionEnVivo.EN_CURSO]
        )
        sin_terminar = [
            a
            for a in await self._actividades.listar_por_materia(materia_id)
            if comision_id in a.comisiones_ids and not a.cerrada(ahora)
        ]
        return TrabajoEnCursoPublicado(len(evaluaciones), len(sesiones), len(sin_terminar))


@dataclass(frozen=True)
class ActividadQueSortearaPublicada:
    """Una actividad que todavía puede iniciarse: de dónde sortea y cuántas preguntas (`US-RT-01`).

    `unidad_tematica` y `tema` en `None` significan «cualquiera».
    """

    titulo: str
    cantidad_preguntas: int
    unidad_tematica: str | None
    tema: str | None


@dataclass(frozen=True)
class SesionSinTerminarPublicada:
    """Una sesión en vivo en espera o en curso, identificada por cuándo se creó (`US-RT-01`)."""

    creada_en: datetime


class UsoDePreguntas:
    """Qué actividades y sesiones están usando las preguntas de un banco (`US-RT-01`)."""

    def __init__(self, session: AsyncSession) -> None:
        """Usa la sesión del consumidor."""
        self._actividades = SQLAlchemyActividadQueryRepository(session)
        self._sesiones = SQLAlchemySesionesEnVivoQueryRepository(session)

    async def actividades_que_pueden_iniciarse(
        self, materia_id: UUID
    ) -> list[ActividadQueSortearaPublicada]:
        """Actividades de período abierto de la materia programadas o abiertas.

        No incluye las cerradas, las vencidas ni las eliminadas.
        """
        ahora = datetime.now(UTC)
        return [
            ActividadQueSortearaPublicada(a.titulo, a.cantidad_preguntas, a.unidad_tematica, a.tema)
            for a in await self._actividades.listar_por_materia(materia_id)
            if not a.cerrada(ahora)
        ]

    async def sesiones_sin_terminar_con(
        self, pregunta_id: UUID
    ) -> list[SesionSinTerminarPublicada]:
        """Sesiones en vivo en espera o en curso que tienen la pregunta en su conjunto."""
        sesiones = await self._sesiones.listar_sin_terminar_con_pregunta(pregunta_id)
        return [SesionSinTerminarPublicada(s.creada_en) for s in sesiones]
