"""Adaptador de `MateriaConsultaPort` — llamada in-process a BC Banco de Preguntas.

Usa solo la interfaz pública de Banco (`ADR-033`, `US-12.4.1`), que recibe ya armada.
"""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.actividad_evaluativa.entities.ports.materia_consulta_port import (
    MateriaConsultaPort,
    MateriaDTO,
)
from src.banco_preguntas.publico import MateriasDeBanco


class MateriaConsultaPortInProcess(MateriaConsultaPort):
    """Implementa `MateriaConsultaPort` sobre la interfaz pública de Banco de Preguntas."""

    def __init__(self, materias: MateriasDeBanco) -> None:
        """Recibe la interfaz de materias de Banco."""
        self._materias = materias

    async def obtener(self, materia_id: UUID) -> MateriaDTO | None:
        """Busca la materia por id, o `None` si no existe."""
        materia = await self._materias.obtener(materia_id)
        if materia is None:
            return None
        return MateriaDTO(id=materia.id, nombre=materia.nombre, activa=materia.activa)


def crear_adaptador_de_materias(session: AsyncSession) -> MateriaConsultaPortInProcess:
    """Arma el adaptador con la interfaz de Banco sobre `session`."""
    return MateriaConsultaPortInProcess(MateriasDeBanco(session))
