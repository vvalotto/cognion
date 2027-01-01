"""Repositorio SQLAlchemy del agregado `TrabajoPractico`."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.trabajos_practicos.entities.errors import ComisionConTrabajo
from src.trabajos_practicos.entities.ports.trabajo_practico_repository_port import (
    TrabajoPracticoRepositoryPort,
)
from src.trabajos_practicos.entities.trabajo_practico import (
    Anulacion,
    Aplicacion,
    Criterio,
    Entrega,
    Pesos,
    TrabajoPractico,
)
from src.trabajos_practicos.frameworks.db.models import (
    COMISION_UNICA,
    AnulacionModel,
    AplicacionModel,
    CriterioModel,
    EntregaModel,
    TrabajoPracticoModel,
)


class SQLAlchemyTrabajoPracticoRepository(TrabajoPracticoRepositoryPort):
    """Guarda el agregado entero; no confirma (lo hace la unidad de trabajo, `ADR-028`)."""

    def __init__(self, session: AsyncSession) -> None:
        """Recibe la sesión async a usar en las operaciones."""
        self._session = session

    async def guardar(self, trabajo: TrabajoPractico) -> None:
        """Ver `TrabajoPracticoRepositoryPort.guardar`.

        Dos pedidos simultáneos para la misma comisión los frena la restricción única. Corre en un
        punto de guardado para que, si falla, no quede nada del trabajo a medio guardar.
        """
        try:
            async with self._session.begin_nested():
                await self._session.merge(_a_modelo(trabajo))
                await self._session.flush()
        except IntegrityError as exc:
            if COMISION_UNICA in str(exc):
                raise ComisionConTrabajo() from exc
            raise

    async def obtener(self, trabajo_id: UUID) -> TrabajoPractico | None:
        """Ver `TrabajoPracticoRepositoryPort.obtener`."""
        modelo = await self._session.get(TrabajoPracticoModel, trabajo_id)
        return None if modelo is None else _a_entidad(modelo)

    async def obtener_para_modificar(
        self, trabajo_id: UUID, *, compartido: bool = False
    ) -> TrabajoPractico | None:
        """Ver `TrabajoPracticoRepositoryPort.obtener_para_modificar`.

        `SELECT … FOR UPDATE` o, si es compartido, `FOR SHARE`.
        """
        consulta = (
            select(TrabajoPracticoModel)
            .where(TrabajoPracticoModel.id == trabajo_id)
            .with_for_update(read=compartido)
            .execution_options(populate_existing=True)
        )
        modelo = (await self._session.execute(consulta)).scalar_one_or_none()
        return None if modelo is None else _a_entidad(modelo)

    async def obtener_de_la_comision(self, comision_id: UUID) -> TrabajoPractico | None:
        """Ver `TrabajoPracticoRepositoryPort.obtener_de_la_comision`."""
        consulta = (
            select(TrabajoPracticoModel)
            .join(AplicacionModel, AplicacionModel.trabajo_id == TrabajoPracticoModel.id)
            .where(AplicacionModel.comision_id == comision_id)
        )
        modelo = (await self._session.execute(consulta)).scalar_one_or_none()
        return None if modelo is None else _a_entidad(modelo)

    async def listar_de_la_materia(self, materia_id: UUID) -> list[TrabajoPractico]:
        """Ver `TrabajoPracticoRepositoryPort.listar_de_la_materia`."""
        consulta = (
            select(TrabajoPracticoModel)
            .where(TrabajoPracticoModel.materia_id == materia_id)
            .order_by(TrabajoPracticoModel.creado_en.desc())
        )
        return [_a_entidad(modelo) for modelo in (await self._session.execute(consulta)).scalars()]


def _a_modelo(trabajo: TrabajoPractico) -> TrabajoPracticoModel:
    """Arma las filas del agregado; el orden sale de la posición en cada lista."""
    return TrabajoPracticoModel(
        id=trabajo.id,
        materia_id=trabajo.materia_id,
        nombre=trabajo.nombre,
        peso_entregas=trabajo.pesos.entregas,
        peso_oral=trabajo.pesos.oral,
        peso_material=trabajo.pesos.material,
        creado_por=trabajo.creado_por,
        creado_en=trabajo.creado_en,
        entregas=[_entrega_a_modelo(e, trabajo.id, i) for i, e in enumerate(trabajo.entregas)],
        aplicaciones=[_aplicacion_a_modelo(a, trabajo.id) for a in trabajo.aplicaciones],
    )


def _entrega_a_modelo(entrega: Entrega, trabajo_id: UUID, orden: int) -> EntregaModel:
    """Arma la fila de una entrega y las de sus criterios."""
    return EntregaModel(
        id=entrega.id,
        trabajo_id=trabajo_id,
        orden=orden,
        nombre=entrega.nombre,
        consigna=entrega.consigna,
        rubrica_fija=entrega.rubrica_fija,
        criterios=[
            CriterioModel(id=c.id, entrega_id=entrega.id, orden=i, texto=c.texto)
            for i, c in enumerate(entrega.criterios)
        ],
    )


def _aplicacion_a_modelo(aplicacion: Aplicacion, trabajo_id: UUID) -> AplicacionModel:
    """Arma la fila de una aplicación y las de sus anulaciones."""
    return AplicacionModel(
        trabajo_id=trabajo_id,
        comision_id=aplicacion.comision_id,
        anulaciones=[
            AnulacionModel(
                trabajo_id=trabajo_id,
                comision_id=aplicacion.comision_id,
                entrega_id=a.entrega_id,
                docente_id=a.docente_id,
                anulada_en=a.anulada_en,
            )
            for a in aplicacion.anulaciones
        ],
    )


def _a_entidad(modelo: TrabajoPracticoModel) -> TrabajoPractico:
    """Reconstruye el agregado desde sus filas."""
    return TrabajoPractico(
        id=modelo.id,
        materia_id=modelo.materia_id,
        nombre=modelo.nombre,
        creado_por=modelo.creado_por,
        creado_en=modelo.creado_en,
        pesos=Pesos(modelo.peso_entregas, modelo.peso_oral, modelo.peso_material),
        entregas=[
            Entrega(
                id=e.id,
                nombre=e.nombre,
                consigna=e.consigna,
                criterios=[Criterio(c.id, c.texto) for c in e.criterios],
                rubrica_fija=e.rubrica_fija,
            )
            for e in modelo.entregas
        ],
        aplicaciones=[
            Aplicacion(
                a.comision_id,
                [Anulacion(n.entrega_id, n.docente_id, n.anulada_en) for n in a.anulaciones],
            )
            for a in modelo.aplicaciones
        ],
    )
