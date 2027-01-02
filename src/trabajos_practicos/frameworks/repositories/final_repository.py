"""Repositorio SQLAlchemy del agregado `EvaluacionFinal` y de su historial."""

from __future__ import annotations

from collections.abc import Collection
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.trabajos_practicos.entities.evaluacion_de_entrega import EstadoDeEntrega, Valor
from src.trabajos_practicos.entities.evaluacion_final import (
    EvaluacionFinal,
    FinalDeEstudiante,
    HechoFinal,
    RenglonFinal,
)
from src.trabajos_practicos.entities.grupo import Firma
from src.trabajos_practicos.entities.ports.final_repository_port import (
    FinalRepositoryPort,
    GrupoConFinalCerrada,
)
from src.trabajos_practicos.frameworks.db.models import (
    FinalEstudianteModel,
    FinalModel,
    GrupoModel,
    HistorialFinalModel,
    OralModel,
)


class SQLAlchemyFinalRepository(FinalRepositoryPort):
    """Guarda el agregado entero; no confirma (lo hace la unidad de trabajo, `ADR-028`)."""

    def __init__(self, session: AsyncSession) -> None:
        """Recibe la sesión async a usar en las operaciones."""
        self._session = session

    async def listar(self, grupos: Collection[UUID]) -> dict[UUID, EvaluacionFinal]:
        """Ver `FinalRepositoryPort.listar`."""
        consulta = select(FinalModel).where(FinalModel.grupo_id.in_(grupos))
        modelos = (await self._session.execute(consulta)).scalars()
        vacias = {grupo_id: EvaluacionFinal(grupo_id) for grupo_id in grupos}
        return vacias | {modelo.grupo_id: _a_entidad(modelo) for modelo in modelos}

    async def obtener_para_modificar(self, grupo_id: UUID) -> EvaluacionFinal:
        """Ver `FinalRepositoryPort.obtener_para_modificar`.

        La primera vez crea la fila, para que haya qué bloquear (`SELECT … FOR UPDATE`).
        """
        await self._session.execute(
            insert(FinalModel)
            .values(grupo_id=grupo_id, estado=EstadoDeEntrega.EN_CURSO.value)
            .on_conflict_do_nothing()
        )
        consulta = (
            select(FinalModel)
            .where(FinalModel.grupo_id == grupo_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return _a_entidad((await self._session.execute(consulta)).scalar_one())

    async def cerradas(self, trabajo_id: UUID) -> list[GrupoConFinalCerrada]:
        """Ver `FinalRepositoryPort.cerradas`."""
        consulta = (
            select(GrupoModel.id, GrupoModel.numero, GrupoModel.comision_id)
            .join(FinalModel, FinalModel.grupo_id == GrupoModel.id)
            .where(
                GrupoModel.trabajo_id == trabajo_id,
                FinalModel.estado == EstadoDeEntrega.CERRADA.value,
            )
            .order_by(GrupoModel.comision_id, GrupoModel.numero)
        )
        return [GrupoConFinalCerrada(*fila) for fila in await self._session.execute(consulta)]

    async def historial(self, grupo_id: UUID) -> list[RenglonFinal]:
        """Ver `FinalRepositoryPort.historial`."""
        consulta = (
            select(HistorialFinalModel)
            .where(HistorialFinalModel.grupo_id == grupo_id)
            .order_by(HistorialFinalModel.id)
        )
        return [_a_renglon(m) for m in (await self._session.execute(consulta)).scalars()]

    async def guardar(self, final: EvaluacionFinal) -> None:
        """Ver `FinalRepositoryPort.guardar`."""
        await self._session.merge(_a_modelo(final))
        await self._session.flush()
        self._session.add_all(_renglon_a_modelo(r, final.grupo_id) for r in final.renglones)
        await self._session.flush()
        final.renglones.clear()


def _a_modelo(final: EvaluacionFinal) -> FinalModel:
    """Arma las filas del agregado."""
    return FinalModel(
        grupo_id=final.grupo_id,
        estado=final.estado.value,
        material=None if final.material is None else final.material.value,
        estudiantes=[
            FinalEstudianteModel(
                grupo_id=final.grupo_id,
                estudiante_id=estudiante_id,
                ausente=suya.ausente,
                nota=suya.nota,
                orales=[
                    OralModel(
                        grupo_id=final.grupo_id,
                        estudiante_id=estudiante_id,
                        docente_id=docente_id,
                        nota=nota,
                    )
                    for docente_id, nota in suya.orales.items()
                ],
            )
            for estudiante_id, suya in final.por_estudiante.items()
        ],
    )


def _renglon_a_modelo(renglon: RenglonFinal, grupo_id: UUID) -> HistorialFinalModel:
    """Arma la fila de un renglón del historial."""
    return HistorialFinalModel(
        grupo_id=grupo_id,
        hecho=renglon.hecho.value,
        estudiante_id=renglon.estudiante_id,
        anterior=renglon.anterior,
        nuevo=renglon.nuevo,
        docente_id=renglon.firma.docente_id,
        en=renglon.firma.en,
    )


def _a_entidad(modelo: FinalModel) -> EvaluacionFinal:
    """Reconstruye el agregado desde sus filas."""
    return EvaluacionFinal(
        grupo_id=modelo.grupo_id,
        material=None if modelo.material is None else Valor(modelo.material),
        por_estudiante={
            fila.estudiante_id: FinalDeEstudiante(
                orales={oral.docente_id: oral.nota for oral in fila.orales},
                ausente=fila.ausente,
                nota=fila.nota,
            )
            for fila in modelo.estudiantes
        },
        estado=EstadoDeEntrega(modelo.estado),
    )


def _a_renglon(modelo: HistorialFinalModel) -> RenglonFinal:
    """Reconstruye un renglón del historial."""
    return RenglonFinal(
        hecho=HechoFinal(modelo.hecho),
        firma=Firma(modelo.docente_id, modelo.en),
        estudiante_id=modelo.estudiante_id,
        anterior=modelo.anterior,
        nuevo=modelo.nuevo,
    )
