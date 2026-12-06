"""Controller del cierre y la reapertura de una comisión (`US-MF-04a`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.interface_adapters.presenters.identidad_presenter import (
    ComisionSalida,
    presentar_comision_con_nombres,
)
from src.identidad.use_cases.cerrar_comision import CerrarComisionUseCase
from src.identidad.use_cases.reabrir_comision import ReabrirComisionUseCase


class ComisionCierreController:
    """Adapta los pedidos de cerrar y reabrir una comisión a sus casos de uso."""

    def __init__(
        self, cerrar_comision: CerrarComisionUseCase, reabrir_comision: ReabrirComisionUseCase
    ) -> None:
        """Recibe los casos de uso de cierre y de reapertura."""
        self._cerrar_comision = cerrar_comision
        self._reabrir_comision = reabrir_comision

    async def cerrar(self, comision_id: UUID, docente_id: UUID) -> ComisionSalida:
        """Cierra la comisión y devuelve su estado."""
        return presentar_comision_con_nombres(
            await self._cerrar_comision.execute(comision_id, docente_id)
        )

    async def reabrir(self, comision_id: UUID, docente_id: UUID) -> ComisionSalida:
        """Reabre la comisión y devuelve su estado."""
        return presentar_comision_con_nombres(
            await self._reabrir_comision.execute(comision_id, docente_id)
        )
