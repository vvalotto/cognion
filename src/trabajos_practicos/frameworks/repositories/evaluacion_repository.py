"""Repositorio SQLAlchemy del agregado `EvaluacionDeEntrega` y de su historial."""

from __future__ import annotations

from collections.abc import Collection
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.trabajos_practicos.entities.evaluacion_de_entrega import (
    Cierre,
    EstadoDeEntrega,
    EvaluacionDeDocente,
    EvaluacionDeEntrega,
    Valor,
)
from src.trabajos_practicos.entities.grupo import Firma
from src.trabajos_practicos.entities.historial_de_evaluacion import (
    HechoDeEvaluacion,
    RenglonDeEvaluacion,
)
from src.trabajos_practicos.entities.ports.evaluacion_repository_port import (
    EvaluacionRepositoryPort,
)
from src.trabajos_practicos.entities.ports.todas_las_evaluaciones_port import (
    TodasLasEvaluacionesPort,
)
from src.trabajos_practicos.frameworks.db.models import (
    EvaluacionDocenteModel,
    EvaluacionModel,
    HistorialDeEvaluacionModel,
    IntegranteAlCierreModel,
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
            .values(grupo_id=grupo_id, entrega_id=entrega_id, estado=EstadoDeEntrega.EN_CURSO.value)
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

    async def historial(self, grupo_id: UUID, entrega_id: UUID) -> list[RenglonDeEvaluacion]:
        """Ver `EvaluacionRepositoryPort.historial`."""
        consulta = (
            select(HistorialDeEvaluacionModel)
            .where(
                HistorialDeEvaluacionModel.grupo_id == grupo_id,
                HistorialDeEvaluacionModel.entrega_id == entrega_id,
            )
            .order_by(HistorialDeEvaluacionModel.id)
        )
        return [_a_renglon(m) for m in (await self._session.execute(consulta)).scalars()]

    async def guardar(self, evaluacion: EvaluacionDeEntrega) -> None:
        """Ver `EvaluacionRepositoryPort.guardar`."""
        await self._session.merge(_a_modelo(evaluacion))
        await self._session.flush()
        self._session.add_all(_renglon_a_modelo(r, evaluacion) for r in evaluacion.renglones)
        await self._session.flush()
        evaluacion.renglones.clear()


class SQLAlchemyTodasLasEvaluaciones(TodasLasEvaluacionesPort):
    """Lee las mismas filas que el repositorio, de muchos grupos a la vez."""

    def __init__(self, session: AsyncSession) -> None:
        """Recibe la sesión async a usar en las consultas."""
        self._session = session

    async def de_los_grupos(self, grupos: Collection[UUID]) -> list[EvaluacionDeEntrega]:
        """Ver `TodasLasEvaluacionesPort.de_los_grupos`."""
        consulta = select(EvaluacionModel).where(EvaluacionModel.grupo_id.in_(grupos))
        return [_a_entidad(modelo) for modelo in (await self._session.execute(consulta)).scalars()]


def _a_modelo(evaluacion: EvaluacionDeEntrega) -> EvaluacionModel:
    """Arma las filas del agregado."""
    clave = {"grupo_id": evaluacion.grupo_id, "entrega_id": evaluacion.entrega_id}
    cierre = evaluacion.cierre
    return EvaluacionModel(
        **clave,
        estado=evaluacion.estado.value,
        primer_cierre_en=cierre.en if cierre else None,
        integrantes=[
            IntegranteAlCierreModel(**clave, estudiante_id=estudiante_id)
            for estudiante_id in (cierre.integrantes if cierre else ())
        ],
        docentes=[
            EvaluacionDocenteModel(
                **clave,
                docente_id=docente_id,
                observacion=suya.observacion,
                confirmada=suya.confirmada,
                conto_al_cerrar=cierre is not None and docente_id in cierre.docentes,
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
        nota=renglon.nota,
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
        estado=EstadoDeEntrega(modelo.estado),
        cierre=_a_cierre(modelo),
    )


def _a_cierre(modelo: EvaluacionModel) -> Cierre | None:
    """El cierre, si alguna vez se cerró."""
    if modelo.primer_cierre_en is None:
        return None
    return Cierre(
        en=modelo.primer_cierre_en,
        integrantes=frozenset(fila.estudiante_id for fila in modelo.integrantes),
        docentes=frozenset(fila.docente_id for fila in modelo.docentes if fila.conto_al_cerrar),
    )


def _a_renglon(modelo: HistorialDeEvaluacionModel) -> RenglonDeEvaluacion:
    """Reconstruye un renglón del historial."""
    return RenglonDeEvaluacion(
        hecho=HechoDeEvaluacion(modelo.hecho),
        firma=Firma(modelo.docente_id, modelo.en),
        anterior=modelo.anterior,
        nuevo=modelo.nuevo,
        criterio_id=modelo.criterio_id,
        nota=modelo.nota,
    )
