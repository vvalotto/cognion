"""Repositorio SQLAlchemy del agregado `EvaluacionDeEntrega` y de su historial."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.trabajos_practicos.entities.evaluacion_de_entrega import (
    EvaluacionDeDocente,
    EvaluacionDeEntrega,
    RenglonDeEvaluacion,
    Valor,
)
from src.trabajos_practicos.entities.ports.evaluacion_repository_port import (
    EvaluacionRepositoryPort,
)
from src.trabajos_practicos.frameworks.db.models import (
    EvaluacionDocenteModel,
    EvaluacionModel,
    HistorialDeEvaluacionModel,
    ValorModel,
)


class SQLAlchemyEvaluacionRepository(EvaluacionRepositoryPort):
    """Guarda el agregado entero; no confirma (lo hace la unidad de trabajo, `ADR-028`)."""

    def __init__(self, session: AsyncSession) -> None:
        """Recibe la sesión async a usar en las operaciones."""
        self._session = session

    async def obtener(self, grupo_id: UUID, entrega_id: UUID) -> EvaluacionDeEntrega:
        """Ver `EvaluacionRepositoryPort.obtener`."""
        modelo = await self._session.get(EvaluacionModel, (grupo_id, entrega_id))
        return EvaluacionDeEntrega(grupo_id, entrega_id) if modelo is None else _a_entidad(modelo)

    async def obtener_para_modificar(self, grupo_id: UUID, entrega_id: UUID) -> EvaluacionDeEntrega:
        """Ver `EvaluacionRepositoryPort.obtener_para_modificar`.

        La primera vez crea la fila, para que haya qué bloquear (`SELECT … FOR UPDATE`).
        """
        await self._session.execute(
            insert(EvaluacionModel)
            .values(grupo_id=grupo_id, entrega_id=entrega_id)
            .on_conflict_do_nothing()
        )
        consulta = (
            select(EvaluacionModel)
            .where(EvaluacionModel.grupo_id == grupo_id, EvaluacionModel.entrega_id == entrega_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )
        return _a_entidad((await self._session.execute(consulta)).scalar_one())

    async def listar(self, grupos: list[UUID], entrega_id: UUID) -> dict[UUID, EvaluacionDeEntrega]:
        """Ver `EvaluacionRepositoryPort.listar`."""
        consulta = select(EvaluacionModel).where(
            EvaluacionModel.grupo_id.in_(grupos), EvaluacionModel.entrega_id == entrega_id
        )
        modelos = (await self._session.execute(consulta)).scalars()
        return {modelo.grupo_id: _a_entidad(modelo) for modelo in modelos}

    async def guardar(self, evaluacion: EvaluacionDeEntrega) -> None:
        """Ver `EvaluacionRepositoryPort.guardar`."""
        await self._session.merge(_a_modelo(evaluacion))
        await self._session.flush()
        self._session.add_all(_renglon_a_modelo(r, evaluacion) for r in evaluacion.renglones)
        await self._session.flush()
        evaluacion.renglones.clear()


def _a_modelo(evaluacion: EvaluacionDeEntrega) -> EvaluacionModel:
    """Arma las filas del agregado."""
    clave = {"grupo_id": evaluacion.grupo_id, "entrega_id": evaluacion.entrega_id}
    return EvaluacionModel(
        **clave,
        docentes=[
            EvaluacionDocenteModel(
                **clave,
                docente_id=docente_id,
                observacion=suya.observacion,
                confirmada=suya.confirmada,
                valores=[
                    ValorModel(
                        **clave, docente_id=docente_id, criterio_id=criterio_id, valor=valor.value
                    )
                    for criterio_id, valor in suya.valores.items()
                ],
            )
            for docente_id, suya in evaluacion.por_docente.items()
        ],
    )


def _renglon_a_modelo(
    renglon: RenglonDeEvaluacion, evaluacion: EvaluacionDeEntrega
) -> HistorialDeEvaluacionModel:
    """Arma la fila de un renglón del historial."""
    return HistorialDeEvaluacionModel(
        grupo_id=evaluacion.grupo_id,
        entrega_id=evaluacion.entrega_id,
        hecho=renglon.hecho.value,
        criterio_id=renglon.criterio_id,
        anterior=renglon.anterior,
        nuevo=renglon.nuevo,
        docente_id=renglon.firma.docente_id,
        en=renglon.firma.en,
    )


def _a_entidad(modelo: EvaluacionModel) -> EvaluacionDeEntrega:
    """Reconstruye el agregado desde sus filas."""
    return EvaluacionDeEntrega(
        grupo_id=modelo.grupo_id,
        entrega_id=modelo.entrega_id,
        por_docente={
            fila.docente_id: EvaluacionDeDocente(
                valores={v.criterio_id: Valor(v.valor) for v in fila.valores},
                observacion=fila.observacion,
                confirmada=fila.confirmada,
            )
            for fila in modelo.docentes
        },
    )
