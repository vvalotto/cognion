"""Controller de las entregas de un trabajo práctico."""

from __future__ import annotations

from uuid import UUID

from src.trabajos_practicos.interface_adapters.presenters.trabajo_practico_presenter import (
    TrabajoPracticoSalida,
    presentar_detalle,
)
from src.trabajos_practicos.use_cases.definir_entregas import (
    AgregarEntregaUseCase,
    CambiarEntregaUseCase,
)
from src.trabajos_practicos.use_cases.detalle_de_trabajo import DetalleDeTrabajoService
from src.trabajos_practicos.use_cases.pedidos import PedidoDeEntrega


class EntregasController:
    """Agrega y cambia entregas; devuelve siempre el trabajo completo."""

    def __init__(
        self,
        agregar: AgregarEntregaUseCase,
        cambiar: CambiarEntregaUseCase,
        detalle: DetalleDeTrabajoService,
    ) -> None:
        """Recibe los casos de uso y el servicio que completa el detalle."""
        self._agregar = agregar
        self._cambiar = cambiar
        self._detalle = detalle

    async def agregar(self, pedido: PedidoDeEntrega) -> TrabajoPracticoSalida:
        """Agrega una entrega al final."""
        trabajo = await self._agregar.execute(pedido)
        return presentar_detalle(await self._detalle.armar(trabajo))

    async def cambiar(self, entrega_id: UUID, pedido: PedidoDeEntrega) -> TrabajoPracticoSalida:
        """Cambia una entrega."""
        trabajo = await self._cambiar.execute(entrega_id, pedido)
        return presentar_detalle(await self._detalle.armar(trabajo))
