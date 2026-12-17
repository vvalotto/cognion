"""Lectura SQL de las cursadas anteriores de un estudiante (`US-13.2.3`)."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import case, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.identidad.entities.inscripcion import EstadoInscripcion
from src.identidad.entities.ports.cursadas_anteriores_port import (
    CursadaAnterior,
    CursadasAnterioresPort,
    MotivoDeCursadaAnterior,
)
from src.identidad.frameworks.db.models import (
    ComisionModel,
    InscripcionModel,
    UsuarioModel,
    comision_docentes,
)


def _motivo(dejada: bool) -> MotivoDeCursadaAnterior:
    return MotivoDeCursadaAnterior.LA_DEJASTE if dejada else MotivoDeCursadaAnterior.CERRADA


class SQLAlchemyCursadasAnterioresRepository(CursadasAnterioresPort):
    """Implementa `CursadasAnterioresPort` con dos consultas, sin una por comisión."""

    def __init__(self, session: AsyncSession) -> None:
        """Recibe la sesión async a usar en las consultas."""
        self._session = session

    async def listar(self, estudiante_id: UUID) -> list[CursadaAnterior]:
        """Inscripciones de baja o en comisiones no abiertas, la más reciente primero."""
        de_baja = InscripcionModel.estado == EstadoInscripcion.DE_BAJA.value
        fecha = case(
            (de_baja, InscripcionModel.baja_en),
            (ComisionModel.cerrada.is_(True), ComisionModel.cerrada_en),
        )
        consulta = (
            select(
                ComisionModel.id, ComisionModel.materia_id, ComisionModel.horario, de_baja, fecha
            )
            .join(InscripcionModel, InscripcionModel.comision_id == ComisionModel.id)
            .where(
                InscripcionModel.estudiante_id == estudiante_id,
                or_(de_baja, ComisionModel.cerrada.is_(True), ComisionModel.activa.is_(False)),
            )
            .order_by(fecha.desc().nulls_last(), ComisionModel.horario)
        )
        filas = (await self._session.execute(consulta)).all()
        docentes = await self._docentes_de([fila[0] for fila in filas])
        return [
            CursadaAnterior(
                id=id_,
                materia_id=materia,
                horario=horario,
                docentes=tuple(docentes.get(id_, ())),
                motivo=_motivo(dejada),
                fecha=cuando,
            )
            for id_, materia, horario, dejada, cuando in filas
        ]

    async def _docentes_de(self, comisiones: list[UUID]) -> dict[UUID, list[str]]:
        """Nombres de los docentes de cada comisión, en orden alfabético."""
        docentes: dict[UUID, list[str]] = {}
        if not comisiones:
            return docentes
        columnas = comision_docentes.c
        consulta = (
            select(columnas.comision_id, UsuarioModel.nombre)
            .join(UsuarioModel, UsuarioModel.id == columnas.docente_id)
            .where(columnas.comision_id.in_(comisiones))
            .order_by(UsuarioModel.nombre)
        )
        for comision_id, nombre in (await self._session.execute(consulta)).all():
            docentes.setdefault(comision_id, []).append(nombre)
        return docentes
