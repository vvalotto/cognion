"""Repositorio SQL de los parámetros de cálculo por comisión (`US-MF-04c`).

Hace `flush()`, no `commit()`: confirma la unidad de trabajo del request (`ADR-028`).
"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.analytics.entities.calculo.parametros import ParametrosDeCalculo
from src.analytics.entities.ports.parametros_de_calculo_repository_port import (
    ParametrosDeCalculoRepositoryPort,
    ParametrosGuardados,
)
from src.analytics.frameworks.db.models import ParametrosDeCalculoModel


class SQLAlchemyParametrosDeCalculoRepository(ParametrosDeCalculoRepositoryPort):
    """Implementa el repositorio sobre la tabla `parametros_de_calculo`."""

    def __init__(self, session: AsyncSession) -> None:
        """Recibe la sesión del request."""
        self._session = session

    async def obtener(self, comision_id: UUID) -> ParametrosDeCalculo | None:
        """Parámetros guardados, o `None`."""
        modelo = ParametrosDeCalculoModel
        fila = (
            await self._session.execute(
                select(modelo.peso_evaluaciones, modelo.no_realizada_cuenta_cero).where(
                    modelo.comision_id == comision_id
                )
            )
        ).one_or_none()
        if fila is None:
            return None
        return ParametrosDeCalculo(fila.peso_evaluaciones, fila.no_realizada_cuenta_cero)

    async def guardar(self, guardados: ParametrosGuardados) -> None:
        """Inserta o reemplaza la fila de la comisión."""
        valores = {
            "peso_evaluaciones": guardados.parametros.peso_evaluaciones,
            "no_realizada_cuenta_cero": guardados.parametros.no_realizada_cuenta_cero,
            "actualizado_por": guardados.actualizado_por,
            "actualizado_en": guardados.actualizado_en,
        }
        await self._session.execute(
            insert(ParametrosDeCalculoModel)
            .values(comision_id=guardados.comision_id, **valores)
            .on_conflict_do_update(index_elements=["comision_id"], set_=valores)
        )
        await self._session.flush()
