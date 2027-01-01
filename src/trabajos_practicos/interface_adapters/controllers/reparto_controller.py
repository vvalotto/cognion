"""Controller de quién evalúa a cada grupo."""

from __future__ import annotations

from uuid import UUID

from src.trabajos_practicos.interface_adapters.presenters.grupos_presenter import (
    GruposSalida,
    presentar_grupos,
)
from src.trabajos_practicos.use_cases.pedidos import PedidoDeDocentes, PedidoSobreGrupo
from src.trabajos_practicos.use_cases.repartir_grupos import (
    AsignarDocentesUseCase,
    QuitarCambioDeDocentesUseCase,
)


class RepartoController:
    """Asigna docentes a un grupo; devuelve siempre todos los grupos."""

    def __init__(
        self, asignar: AsignarDocentesUseCase, quitar: QuitarCambioDeDocentesUseCase
    ) -> None:
        """Recibe los casos de uso."""
        self._asignar = asignar
        self._quitar = quitar

    async def asignar(self, pedido: PedidoDeDocentes) -> GruposSalida:
        """Los docentes del grupo o, si el pedido la dice, solo los de una entrega."""
        return presentar_grupos(await self._asignar.execute(pedido))

    async def quitar_cambio(self, pedido: PedidoSobreGrupo, entrega_id: UUID) -> GruposSalida:
        """La entrega vuelve a los docentes del grupo."""
        return presentar_grupos(await self._quitar.execute(pedido, entrega_id))
