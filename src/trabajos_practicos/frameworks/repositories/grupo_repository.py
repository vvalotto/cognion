"""Repositorio SQLAlchemy del agregado `Grupo` y de su historial."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.trabajos_practicos.entities.errors import YaTieneGrupo
from src.trabajos_practicos.entities.grupo import Grupo, Renglon
from src.trabajos_practicos.entities.ports.grupo_repository_port import (
    GrupoRepositoryPort,
    LugarDelGrupo,
)
from src.trabajos_practicos.frameworks.db.models import (
    ESTUDIANTE_UNICO,
    DocenteDeEntregaModel,
    DocenteDelGrupoModel,
    EvaluacionDocenteModel,
    GrupoModel,
    HistorialModel,
    IntegranteModel,
)


class SQLAlchemyGrupoRepository(GrupoRepositoryPort):
    """Guarda el agregado entero; no confirma (lo hace la unidad de trabajo, `ADR-028`)."""

    def __init__(self, session: AsyncSession) -> None:
        """Recibe la sesión async a usar en las operaciones."""
        self._session = session

    async def guardar(self, grupo: Grupo) -> None:
        """Ver `GrupoRepositoryPort.guardar`.

        Corre en un punto de guardado para que, si falla, no quede nada a medio guardar.
        """
        try:
            async with self._session.begin_nested():
                await self._session.merge(_a_modelo(grupo))
                await self._session.flush()
                self._session.add_all(_renglon_a_modelo(r, grupo.id) for r in grupo.renglones)
                await self._session.flush()
        except IntegrityError as exc:
            if ESTUDIANTE_UNICO in str(exc):
                raise YaTieneGrupo() from exc
            raise
        grupo.renglones.clear()

    async def lugar_de(self, grupo_id: UUID) -> LugarDelGrupo | None:
        """Ver `GrupoRepositoryPort.lugar_de`."""
        consulta = select(GrupoModel.trabajo_id, GrupoModel.comision_id).where(
            GrupoModel.id == grupo_id
        )
        fila = (await self._session.execute(consulta)).one_or_none()
        return None if fila is None else LugarDelGrupo(*fila)

    async def listar(self, lugar: LugarDelGrupo) -> list[Grupo]:
        """Ver `GrupoRepositoryPort.listar`."""
        consulta = (
            select(GrupoModel)
            .where(
                GrupoModel.trabajo_id == lugar.trabajo_id,
                GrupoModel.comision_id == lugar.comision_id,
            )
            .order_by(GrupoModel.numero)
        )
        return [_a_entidad(modelo) for modelo in (await self._session.execute(consulta)).scalars()]

    async def hay_evaluaciones_confirmadas(self, lugar: LugarDelGrupo) -> bool:
        """Ver `GrupoRepositoryPort.hay_evaluaciones_confirmadas`."""
        consulta = (
            select(GrupoModel.id)
            .join(EvaluacionDocenteModel, EvaluacionDocenteModel.grupo_id == GrupoModel.id)
            .where(
                GrupoModel.trabajo_id == lugar.trabajo_id,
                GrupoModel.comision_id == lugar.comision_id,
                EvaluacionDocenteModel.confirmada,
            )
        )
        return (await self._session.execute(consulta.limit(1))).first() is not None


def _a_modelo(grupo: Grupo) -> GrupoModel:
    """Arma las filas del agregado."""
    return GrupoModel(
        id=grupo.id,
        trabajo_id=grupo.trabajo_id,
        comision_id=grupo.comision_id,
        numero=grupo.numero,
        integrantes=[
            IntegranteModel(grupo_id=grupo.id, estudiante_id=e, comision_id=grupo.comision_id)
            for e in grupo.integrantes
        ],
        docentes=[DocenteDelGrupoModel(grupo_id=grupo.id, docente_id=d) for d in grupo.docentes],
        docentes_por_entrega=[
            DocenteDeEntregaModel(grupo_id=grupo.id, entrega_id=entrega_id, docente_id=d)
            for entrega_id, docentes in grupo.cambios_por_entrega.items()
            for d in docentes
        ],
    )


def _renglon_a_modelo(renglon: Renglon, grupo_id: UUID) -> HistorialModel:
    """Arma la fila de un renglón del historial."""
    return HistorialModel(
        grupo_id=grupo_id,
        entrega_id=renglon.entrega_id,
        hecho=renglon.hecho.value,
        anterior=sorted(map(str, renglon.anterior)),
        nuevo=sorted(map(str, renglon.nuevo)),
        docente_id=renglon.firma.docente_id,
        en=renglon.firma.en,
    )


def _a_entidad(modelo: GrupoModel) -> Grupo:
    """Reconstruye el agregado desde sus filas."""
    cambios: dict[UUID, set[UUID]] = {}
    for fila in modelo.docentes_por_entrega:
        cambios.setdefault(fila.entrega_id, set()).add(fila.docente_id)
    return Grupo(
        id=modelo.id,
        trabajo_id=modelo.trabajo_id,
        comision_id=modelo.comision_id,
        numero=modelo.numero,
        integrantes={i.estudiante_id for i in modelo.integrantes},
        docentes={d.docente_id for d in modelo.docentes},
        cambios_por_entrega=cambios,
    )
