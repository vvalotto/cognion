"""Repositorio SQLAlchemy del control antes de abrir una comisión (`US-13.3.3`)."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.identidad.entities.conflicto_de_apertura import EstudianteEnOtraComision
from src.identidad.entities.inscripcion import EstadoInscripcion
from src.identidad.entities.ports.conflicto_de_apertura_port import ConflictoDeAperturaPort
from src.identidad.frameworks.db.models import (
    ComisionModel,
    EstudianteModel,
    InscripcionModel,
    UsuarioModel,
)


def _inscriptos(comision_id: UUID) -> Select[tuple[UUID]]:
    """Ids de los estudiantes con inscripción activa en la comisión."""
    return select(InscripcionModel.estudiante_id).where(
        InscripcionModel.comision_id == comision_id,
        InscripcionModel.estado == EstadoInscripcion.ACTIVA.value,
    )


class SQLAlchemyConflictoDeAperturaRepository(ConflictoDeAperturaPort):
    """Consulta los choques usando SQLAlchemy async."""

    def __init__(self, session: AsyncSession) -> None:
        """Recibe la sesión async a usar en las operaciones."""
        self._session = session

    async def bloquear_inscriptos(self, comision_id: UUID) -> None:
        """`SELECT … FOR UPDATE` sobre los inscriptos, por id para no trabarse entre pedidos."""
        await self._session.execute(
            select(EstudianteModel.id)
            .where(EstudianteModel.id.in_(_inscriptos(comision_id)))
            .order_by(EstudianteModel.id)
            .with_for_update()
        )

    async def en_otra_abierta(
        self, comision_id: UUID, materia_id: UUID
    ) -> list[EstudianteEnOtraComision]:
        """Inscriptos con otra inscripción activa en una comisión abierta de la materia."""
        consulta = (
            select(UsuarioModel.nombre, ComisionModel.horario)
            .join(InscripcionModel, InscripcionModel.estudiante_id == UsuarioModel.id)
            .join(ComisionModel, ComisionModel.id == InscripcionModel.comision_id)
            .where(
                UsuarioModel.id.in_(_inscriptos(comision_id)),
                InscripcionModel.estado == EstadoInscripcion.ACTIVA.value,
                ComisionModel.id != comision_id,
                ComisionModel.materia_id == materia_id,
                ComisionModel.activa.is_(True),
                ComisionModel.cerrada.is_(False),
            )
            .order_by(UsuarioModel.nombre, UsuarioModel.id)
        )
        filas = (await self._session.execute(consulta)).all()
        return [EstudianteEnOtraComision(nombre, horario) for nombre, horario in filas]
