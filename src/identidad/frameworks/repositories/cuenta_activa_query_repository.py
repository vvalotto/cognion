"""Consulta mínima de si una cuenta sigue activa, para cada pedido autenticado (`US-RT-08`)."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.identidad.frameworks.db.models import UsuarioModel


class SQLAlchemyCuentaActivaQueryRepository:
    """Lee una sola columna: se consulta una vez por pedido y no debe cargar el perfil."""

    def __init__(self, session: AsyncSession) -> None:
        """Usa la sesión del pedido."""
        self._session = session

    async def esta_activa(self, usuario_id: UUID) -> bool:
        """Dice si la cuenta existe y no está deshabilitada; el bloqueo temporal no cuenta."""
        deshabilitada = await self._session.scalar(
            select(UsuarioModel.deshabilitada).where(UsuarioModel.id == usuario_id)
        )
        return deshabilitada is False
