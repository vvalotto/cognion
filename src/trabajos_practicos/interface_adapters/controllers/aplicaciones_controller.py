"""Controller del uso de un trabajo práctico en las comisiones."""

from __future__ import annotations

from uuid import UUID

from src.trabajos_practicos.interface_adapters.presenters.trabajo_practico_presenter import (
    TrabajoPracticoSalida,
    presentar_detalle,
)
from src.trabajos_practicos.use_cases.definir_entregas import AnularEntregaUseCase
from src.trabajos_practicos.use_cases.detalle_de_trabajo import DetalleDeTrabajoService
from src.trabajos_practicos.use_cases.pedidos import PedidoEnComision
from src.trabajos_practicos.use_cases.usar_en_otra_comision import (
    AplicarAComisionUseCase,
    CopiarTrabajoPracticoUseCase,
)


class AplicacionesController:
    """Aplica, copia y anula por comisión; devuelve siempre el trabajo completo."""

    def __init__(
        self,
        aplicar: AplicarAComisionUseCase,
        copiar: CopiarTrabajoPracticoUseCase,
        anular: AnularEntregaUseCase,
        detalle: DetalleDeTrabajoService,
    ) -> None:
        """Recibe los casos de uso y el servicio que completa el detalle."""
        self._aplicar = aplicar
        self._copiar = copiar
        self._anular = anular
        self._detalle = detalle

    async def aplicar(self, pedido: PedidoEnComision) -> TrabajoPracticoSalida:
        """Aplica el trabajo a otra comisión."""
        trabajo = await self._aplicar.execute(pedido)
        return presentar_detalle(await self._detalle.armar(trabajo))

    async def copiar(self, pedido: PedidoEnComision) -> TrabajoPracticoSalida:
        """Copia el trabajo para una comisión; devuelve la copia."""
        copia = await self._copiar.execute(pedido)
        return presentar_detalle(await self._detalle.armar(copia))

    async def anular(self, pedido: PedidoEnComision, entrega_id: UUID) -> TrabajoPracticoSalida:
        """Anula una entrega en una comisión."""
        trabajo = await self._anular.execute(pedido, entrega_id)
        return presentar_detalle(await self._detalle.armar(trabajo))
