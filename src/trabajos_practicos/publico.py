"""Interfaz pública de Trabajos prácticos (`ADR-033`, `ADR-044` §6).

Lo único de este contexto que otros pueden importar. Recibe la sesión y contesta con tipos propios.
"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.trabajos_practicos.frameworks.repositories.uso_query import (
    comision_tiene_trabajo,
    cuenta_figura,
    materia_tiene_trabajos,
)


class UsoDeTrabajosPracticos:
    """Qué usan los trabajos prácticos: quien pregunta no puede borrarlo de verdad."""

    def __init__(self, session: AsyncSession) -> None:
        """Usa la sesión del consumidor."""
        self._session = session

    async def comision_tiene_trabajo(self, comision_id: UUID) -> bool:
        """Si la comisión tiene un trabajo práctico aplicado."""
        return await comision_tiene_trabajo(self._session, comision_id)

    async def materia_tiene_trabajos(self, materia_id: UUID) -> bool:
        """Si la materia tiene algún trabajo práctico."""
        return await materia_tiene_trabajos(self._session, materia_id)

    async def cuenta_figura(self, usuario_id: UUID) -> bool:
        """Si la cuenta, de un estudiante o de un docente, figura en algún trabajo práctico."""
        return await cuenta_figura(self._session, usuario_id)
