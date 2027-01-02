"""Controller del resumen de la comisión."""

from __future__ import annotations

from uuid import UUID

from src.trabajos_practicos.interface_adapters.presenters.resumen_presenter import (
    PendienteSalida,
    ResumenSalida,
    presentar_pendientes,
    presentar_resumen,
)
from src.trabajos_practicos.use_cases.consultar_resumen import (
    ConsultarPendientesUseCase,
    ConsultarResumenUseCase,
)
from src.trabajos_practicos.use_cases.detalle_de_trabajo import DetalleDeTrabajoService
from src.trabajos_practicos.use_cases.pedidos import PedidoEnComision


class ResumenController:
    """Las notas de toda la comisión y lo que falta cerrar."""

    def __init__(
        self,
        consultar: ConsultarResumenUseCase,
        pendientes: ConsultarPendientesUseCase,
        detalle: DetalleDeTrabajoService,
    ) -> None:
        """Recibe los casos de uso y el servicio que nombra la materia y la comisión."""
        self._consultar = consultar
        self._pendientes = pendientes
        self._detalle = detalle

    async def consultar(self, pedido: PedidoEnComision) -> ResumenSalida:
        """El resumen, con lo que puede ver quien consulta."""
        resumen = await self._consultar.execute(pedido)
        return presentar_resumen(resumen, await self._detalle.armar(resumen.grupos.trabajo))

    async def pendientes(self, docente_id: UUID, comision_id: UUID) -> list[PendienteSalida]:
        """Qué queda sin cerrar; vacío si no hay trabajo práctico o no falta nada."""
        return presentar_pendientes(await self._pendientes.execute(docente_id, comision_id))
