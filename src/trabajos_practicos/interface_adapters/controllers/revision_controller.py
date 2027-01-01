"""Controller de la nota de un grupo en una entrega."""

from __future__ import annotations

from src.trabajos_practicos.interface_adapters.presenters.revision_presenter import (
    RevisionSalida,
    presentar_revision,
)
from src.trabajos_practicos.use_cases.cerrar_entrega import (
    CerrarEntregaUseCase,
    ConsultarRevisionUseCase,
    ReabrirEntregaUseCase,
)
from src.trabajos_practicos.use_cases.pedidos import PedidoDeCierre, PedidoDeEvaluacion


class RevisionController:
    """Consulta, cierra y reabre; devuelve siempre la revisión como quedó."""

    def __init__(
        self,
        consultar: ConsultarRevisionUseCase,
        cerrar: CerrarEntregaUseCase,
        reabrir: ReabrirEntregaUseCase,
    ) -> None:
        """Recibe los casos de uso."""
        self._consultar = consultar
        self._cerrar = cerrar
        self._reabrir = reabrir

    async def consultar(self, pedido: PedidoDeEvaluacion) -> RevisionSalida:
        """La revisión, con lo que puede ver quien consulta."""
        return presentar_revision(await self._consultar.execute(pedido))

    async def cerrar(self, pedido: PedidoDeCierre) -> RevisionSalida:
        """Cierra la entrega del grupo."""
        await self._cerrar.execute(pedido)
        return await self.consultar(pedido)

    async def reabrir(self, pedido: PedidoDeEvaluacion) -> RevisionSalida:
        """Reabre la entrega del grupo."""
        await self._reabrir.execute(pedido)
        return await self.consultar(pedido)
