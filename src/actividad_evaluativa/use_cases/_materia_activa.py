"""Verificación común: la materia no está dada de baja (`US-RT-10`, `BAN-PR-03`)."""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.entities.errors import MateriaDeshabilitada, MateriaNoExiste
from src.actividad_evaluativa.entities.ports.materia_consulta_port import (
    MateriaConsultaPort,
    MateriaDTO,
)


async def exigir_materia_activa(
    materia_consulta: MateriaConsultaPort, materia_id: UUID
) -> MateriaDTO:
    """Devuelve la materia.

    Levanta `MateriaNoExiste` si no existe y `MateriaDeshabilitada` si está dada de baja.
    """
    materia = await materia_consulta.obtener(materia_id)
    if materia is None:
        raise MateriaNoExiste(materia_id)
    if not materia.activa:
        raise MateriaDeshabilitada(materia_id)
    return materia
