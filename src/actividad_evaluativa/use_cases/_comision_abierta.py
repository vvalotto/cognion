"""Verificación común: la comisión no está cerrada (`US-MF-04a`)."""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.entities.errors import ComisionCerrada
from src.actividad_evaluativa.entities.ports.comision_consulta_port import ComisionConsultaPort


async def exigir_comision_abierta(
    comision_consulta: ComisionConsultaPort, comision_id: UUID
) -> None:
    """Levanta `ComisionCerrada` si la comisión está cerrada."""
    if await comision_consulta.esta_cerrada(comision_id):
        raise ComisionCerrada(comision_id)
