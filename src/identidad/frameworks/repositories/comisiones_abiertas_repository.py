"""Lectura SQL de las comisiones abiertas, vistas por un estudiante (`US-13.2.2`)."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.identidad.entities.inscripcion import EstadoInscripcion
from src.identidad.entities.ports.comisiones_abiertas_port import (
    ComisionAbierta,
    ComisionesAbiertasPort,
)
from src.identidad.frameworks.db.models import (
    ComisionModel,
    InscripcionModel,
    UsuarioModel,
    comision_docentes,
)


class SQLAlchemyComisionesAbiertasRepository(ComisionesAbiertasPort):
    """Implementa `ComisionesAbiertasPort` con tres consultas, sin una por comisión."""

    def __init__(self, session: AsyncSession) -> None:
        """Recibe la sesión async a usar en las consultas."""
        self._session = session

    async def listar(self, estudiante_id: UUID) -> list[ComisionAbierta]:
        """Comisiones abiertas y habilitadas, con sus docentes por nombre."""
        abierta = (ComisionModel.activa.is_(True), ComisionModel.cerrada.is_(False))
        comisiones = (
            await self._session.execute(
                select(ComisionModel.id, ComisionModel.materia_id, ComisionModel.horario).where(
                    *abierta
                )
            )
        ).all()
        docentes: dict[UUID, list[str]] = {}
        asignados = (
            select(comision_docentes.c.comision_id, UsuarioModel.nombre)
            .join(UsuarioModel, UsuarioModel.id == comision_docentes.c.docente_id)
            .join(ComisionModel, ComisionModel.id == comision_docentes.c.comision_id)
            .where(*abierta)
            .order_by(UsuarioModel.nombre)
        )
        for comision_id, nombre in (await self._session.execute(asignados)).all():
            docentes.setdefault(comision_id, []).append(nombre)
        propias = set(
            (
                await self._session.execute(
                    select(InscripcionModel.comision_id).where(
                        InscripcionModel.estudiante_id == estudiante_id,
                        InscripcionModel.estado == EstadoInscripcion.ACTIVA.value,
                    )
                )
            ).scalars()
        )
        return [
            ComisionAbierta(id_, materia, horario, tuple(docentes.get(id_, ())), id_ in propias)
            for id_, materia, horario in comisiones
        ]
