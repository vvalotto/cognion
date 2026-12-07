"""Acceso de un docente a una comisión para configurar su cálculo (`US-MF-04c`)."""

from __future__ import annotations

from uuid import UUID

from src.analytics.entities.errors import (
    ComisionNoAutorizada,
    ComisionNoExiste,
    ComisionYaCerrada,
)
from src.analytics.entities.ports.comision_consulta_port import (
    CierreDeComision,
    ComisionConsultaPort,
)


class AccesoAComision:
    """Verifica que el docente pueda ver, o además modificar, el cálculo de la comisión."""

    def __init__(self, comision_consulta: ComisionConsultaPort) -> None:
        """Recibe la consulta de comisiones."""
        self._comision_consulta = comision_consulta

    async def comision(self, docente_id: UUID, comision_id: UUID) -> CierreDeComision:
        """La comisión, si el docente está asignado (403) y existe (404)."""
        if not await self._comision_consulta.esta_asignado_a_comision(docente_id, comision_id):
            raise ComisionNoAutorizada(comision_id)
        comision = await self._comision_consulta.obtener_cierre(comision_id)
        if comision is None:
            raise ComisionNoExiste(comision_id)
        return comision

    async def comision_abierta(self, docente_id: UUID, comision_id: UUID) -> CierreDeComision:
        """Como `comision`, y además rechaza una comisión cerrada (409)."""
        comision = await self.comision(docente_id, comision_id)
        if comision.cerrada_en is not None:
            raise ComisionYaCerrada(comision_id)
        return comision
