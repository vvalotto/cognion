"""Lecturas de inscripciones para la interfaz pública de Identidad (`US-13.1.2`)."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.identidad.entities.inscripcion import EstadoInscripcion
from src.identidad.frameworks.db.models import (
    ComisionModel,
    InscripcionModel,
    UsuarioModel,
    comision_docentes,
)


async def inscripciones_de(
    session: AsyncSession, estudiante_id: UUID
) -> list[tuple[UUID, UUID, bool, bool]]:
    """Por cada inscripción: comisión, materia, si está activa y si la comisión está abierta.

    Trae también las dadas de baja, de la más antigua a la más reciente.
    """
    consulta = (
        select(
            InscripcionModel.comision_id,
            ComisionModel.materia_id,
            InscripcionModel.estado,
            ComisionModel.cerrada,
        )
        .join(ComisionModel, ComisionModel.id == InscripcionModel.comision_id)
        .where(InscripcionModel.estudiante_id == estudiante_id)
        .order_by(InscripcionModel.inscripta_en, InscripcionModel.comision_id)
    )
    filas = (await session.execute(consulta)).all()
    return [
        (comision, materia, estado == EstadoInscripcion.ACTIVA.value, not cerrada)
        for comision, materia, estado, cerrada in filas
    ]


async def comisiones_del_docente_en(
    session: AsyncSession, docente_id: UUID, materia_id: UUID
) -> frozenset[UUID]:
    """Comisiones de la materia que el docente tiene asignadas, cerradas o no."""
    consulta = (
        select(comision_docentes.c.comision_id)
        .join(ComisionModel, ComisionModel.id == comision_docentes.c.comision_id)
        .where(
            comision_docentes.c.docente_id == docente_id,
            ComisionModel.materia_id == materia_id,
        )
    )
    return frozenset((await session.execute(consulta)).scalars().all())


async def docentes_de(session: AsyncSession, comision_id: UUID) -> list[tuple[UUID, str]]:
    """Docentes asignados a la comisión con la cuenta habilitada, por nombre."""
    consulta = (
        select(UsuarioModel.id, UsuarioModel.nombre)
        .join(comision_docentes, comision_docentes.c.docente_id == UsuarioModel.id)
        .where(
            comision_docentes.c.comision_id == comision_id, UsuarioModel.deshabilitada.is_(False)
        )
        .order_by(UsuarioModel.nombre, UsuarioModel.id)
    )
    return [(docente, nombre) for docente, nombre in (await session.execute(consulta)).all()]
