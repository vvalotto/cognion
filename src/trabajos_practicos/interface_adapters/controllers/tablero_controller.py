"""Controller del tablero de una entrega."""

from __future__ import annotations

from uuid import UUID

from src.trabajos_practicos.interface_adapters.presenters.tablero_presenter import (
    TableroSalida,
    presentar_tablero,
)
from src.trabajos_practicos.use_cases.consultar_tablero import ConsultarTableroUseCase
from src.trabajos_practicos.use_cases.pedidos import PedidoEnComision


class TableroController:
    """Muestra cómo va cada grupo."""

    def __init__(self, consultar: ConsultarTableroUseCase) -> None:
        """Recibe el caso de uso."""
        self._consultar = consultar

    async def consultar(self, pedido: PedidoEnComision, entrega_id: UUID) -> TableroSalida:
        """Los grupos de la comisión en esa entrega."""
        return presentar_tablero(await self._consultar.execute(pedido, entrega_id))
