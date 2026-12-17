"""Repositorio SQLAlchemy de inscripciones (`US-13.1.1`)."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.identidad.entities.inscripcion import EstadoInscripcion, Inscripcion
from src.identidad.entities.ports.inscripcion_repository_port import InscripcionRepositoryPort
from src.identidad.frameworks.db.models import ComisionModel, EstudianteModel, InscripcionModel
from src.identidad.frameworks.repositories.inscripciones_query import inscripciones_de


async def comision_vigente_de(session: AsyncSession, estudiante_id: UUID) -> UUID | None:
    """Comisión de su inscripción activa: prefiere una abierta y, después, la más reciente."""
    consulta = (
        select(InscripcionModel.comision_id)
        .join(ComisionModel, ComisionModel.id == InscripcionModel.comision_id)
        .where(
            InscripcionModel.estudiante_id == estudiante_id,
            InscripcionModel.estado == EstadoInscripcion.ACTIVA.value,
        )
        .order_by(
            (ComisionModel.activa & ~ComisionModel.cerrada).desc(),
            InscripcionModel.inscripta_en.desc(),
        )
        .limit(1)
    )
    return (await session.execute(consulta)).scalar_one_or_none()


class SQLAlchemyInscripcionRepository(InscripcionRepositoryPort):
    """Persiste inscripciones usando SQLAlchemy async."""

    def __init__(self, session: AsyncSession) -> None:
        """Recibe la sesión async a usar en las operaciones."""
        self._session = session

    async def bloquear_estudiante(self, estudiante_id: UUID) -> bool:
        """Toma la fila del estudiante con `SELECT … FOR UPDATE`; `False` si no existe."""
        resultado = await self._session.execute(
            select(EstudianteModel.id).where(EstudianteModel.id == estudiante_id).with_for_update()
        )
        return resultado.scalar_one_or_none() is not None

    async def obtener(self, estudiante_id: UUID, comision_id: UUID) -> Inscripcion | None:
        """Busca la inscripción del par, activa o de baja."""
        modelo = await self._session.get(InscripcionModel, (estudiante_id, comision_id))
        if modelo is None:
            return None
        return Inscripcion(
            estudiante_id=modelo.estudiante_id,
            comision_id=modelo.comision_id,
            inscripta_en=modelo.inscripta_en,
            estado=EstadoInscripcion(modelo.estado),
            baja_en=modelo.baja_en,
            baja_por=modelo.baja_por,
        )

    async def cursa_materia(self, estudiante_id: UUID, materia_id: UUID) -> bool:
        """Si tiene una inscripción activa en una comisión abierta y habilitada de la materia."""
        return await self.comision_que_cursa(estudiante_id, materia_id) is not None

    async def comision_que_cursa(self, estudiante_id: UUID, materia_id: UUID) -> UUID | None:
        """La comisión abierta y habilitada de la materia en la que tiene inscripción activa."""
        consulta = (
            select(InscripcionModel.comision_id)
            .join(ComisionModel, ComisionModel.id == InscripcionModel.comision_id)
            .where(
                InscripcionModel.estudiante_id == estudiante_id,
                InscripcionModel.estado == EstadoInscripcion.ACTIVA.value,
                ComisionModel.materia_id == materia_id,
                ComisionModel.activa.is_(True),
                ComisionModel.cerrada.is_(False),
            )
            .limit(1)
        )
        return (await self._session.execute(consulta)).scalar_one_or_none()

    async def materias_activas(self, estudiante_id: UUID) -> list[UUID]:
        """Materias en las que tiene alguna inscripción activa, sin repetir."""
        filas = await inscripciones_de(self._session, estudiante_id)
        return list(dict.fromkeys(materia for _, materia, activa, _ in filas if activa))

    async def guardar(self, inscripcion: Inscripcion) -> None:
        """Crea o actualiza la fila del par; no confirma (lo hace la unidad de trabajo)."""
        await self._session.merge(
            InscripcionModel(
                estudiante_id=inscripcion.estudiante_id,
                comision_id=inscripcion.comision_id,
                estado=inscripcion.estado.value,
                inscripta_en=inscripcion.inscripta_en,
                baja_en=inscripcion.baja_en,
                baja_por=inscripcion.baja_por,
            )
        )
        await self._session.flush()
