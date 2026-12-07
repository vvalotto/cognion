"""Adaptador de `MateriaConsultaPort`: llamada in-process a Banco de Preguntas (`US-MF-04b`).

Usa solo la interfaz pública de Banco (`ADR-033`).
"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.analytics.entities.ports.materia_consulta_port import MateriaConsultaPort
from src.banco_preguntas.publico import MateriasDeBanco


class MateriaConsultaPortInProcess(MateriaConsultaPort):
    """Implementa `MateriaConsultaPort` sobre la interfaz de materias de Banco."""

    def __init__(self, materias: MateriasDeBanco) -> None:
        """Recibe la interfaz de materias de Banco."""
        self._materias = materias

    async def nombre_de(self, materia_id: UUID) -> str | None:
        """Ver `MateriaConsultaPort.nombre_de`."""
        materia = await self._materias.obtener(materia_id)
        return None if materia is None else materia.nombre


def crear_adaptador_de_materias(session: AsyncSession) -> MateriaConsultaPortInProcess:
    """Arma el adaptador con la interfaz de Banco sobre `session`."""
    return MateriaConsultaPortInProcess(MateriasDeBanco(session))
