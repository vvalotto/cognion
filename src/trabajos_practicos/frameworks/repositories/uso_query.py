"""Lecturas para la interfaz pública: qué comisiones y materias usan trabajos prácticos."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.trabajos_practicos.frameworks.db.models import AplicacionModel, TrabajoPracticoModel


async def comision_tiene_trabajo(session: AsyncSession, comision_id: UUID) -> bool:
    """Si la comisión tiene un trabajo práctico aplicado."""
    consulta = select(AplicacionModel.trabajo_id).where(AplicacionModel.comision_id == comision_id)
    return (await session.execute(consulta.limit(1))).first() is not None


async def materia_tiene_trabajos(session: AsyncSession, materia_id: UUID) -> bool:
    """Si la materia tiene algún trabajo práctico."""
    consulta = select(TrabajoPracticoModel.id).where(TrabajoPracticoModel.materia_id == materia_id)
    return (await session.execute(consulta.limit(1))).first() is not None
