"""Casos de uso sobre las entregas: agregar y cambiar."""

from __future__ import annotations

from uuid import UUID

from src.trabajos_practicos.entities.ports.trabajo_practico_repository_port import (
    TrabajoPracticoRepositoryPort,
)
from src.trabajos_practicos.entities.trabajo_practico import TrabajoPractico
from src.trabajos_practicos.use_cases.guarda_de_nota_final import GuardaDeNotaFinal
from src.trabajos_practicos.use_cases.pedidos import PedidoDeEntrega
from src.trabajos_practicos.use_cases.permisos import PermisosDeTrabajo


class AgregarEntregaUseCase:
    """Agrega una entrega al final del trabajo."""

    def __init__(
        self,
        repositorio: TrabajoPracticoRepositoryPort,
        permisos: PermisosDeTrabajo,
        guarda: GuardaDeNotaFinal,
    ) -> None:
        """Recibe el repositorio, los permisos y la guarda de las notas finales."""
        self._repositorio = repositorio
        self._permisos = permisos
        self._guarda = guarda

    async def execute(self, pedido: PedidoDeEntrega) -> TrabajoPractico:
        """La agrega; levanta `NotaFinalCerrada` si algún grupo del trabajo ya la tiene."""
        trabajo = await self._permisos.para_editar(pedido)
        await self._guarda.exigir_ninguna(trabajo.id)
        trabajo.agregar_entrega(pedido.contenido())
        await self._repositorio.guardar(trabajo)
        return trabajo


class CambiarEntregaUseCase:
    """Cambia nombre, consigna y criterios de una entrega, en todas las comisiones."""

    def __init__(
        self, repositorio: TrabajoPracticoRepositoryPort, permisos: PermisosDeTrabajo
    ) -> None:
        """Recibe el repositorio y los permisos."""
        self._repositorio = repositorio
        self._permisos = permisos

    async def execute(self, entrega_id: UUID, pedido: PedidoDeEntrega) -> TrabajoPractico:
        """Cambia la entrega; levanta `RubricaFija` si ya se evaluó con ella."""
        trabajo = await self._permisos.para_editar(pedido)
        trabajo.cambiar_entrega(entrega_id, pedido.contenido())
        await self._repositorio.guardar(trabajo)
        return trabajo
