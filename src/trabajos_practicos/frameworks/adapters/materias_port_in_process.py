"""Adaptador de `MateriasPort` — llamada in-process a Banco por su interfaz pública."""

from __future__ import annotations

from uuid import UUID

from src.banco_preguntas.publico import MateriasDeBanco
from src.trabajos_practicos.entities.ports.materias_port import MateriasPort


class MateriasPortInProcess(MateriasPort):
    """Implementa `MateriasPort` sobre la interfaz de materias de Banco."""

    def __init__(self, materias: MateriasDeBanco) -> None:
        """Recibe la interfaz de materias de Banco."""
        self._materias = materias

    async def nombre_de(self, materia_id: UUID) -> str | None:
        """Ver `MateriasPort.nombre_de`."""
        materia = await self._materias.obtener(materia_id)
        return None if materia is None else materia.nombre
