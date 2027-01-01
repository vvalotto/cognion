"""Casos de uso sobre las entregas: agregar, cambiar y anular en una comisión."""

from __future__ import annotations

from uuid import UUID

from src.shared.entities.ports.reloj import Reloj
from src.trabajos_practicos.entities.ports.trabajo_practico_repository_port import (
    TrabajoPracticoRepositoryPort,
)
from src.trabajos_practicos.entities.trabajo_practico import TrabajoPractico
from src.trabajos_practicos.use_cases.pedidos import PedidoDeEntrega, PedidoEnComision
from src.trabajos_practicos.use_cases.permisos import PermisosDeTrabajo


class AgregarEntregaUseCase:
    """Agrega una entrega al final del trabajo."""

    def __init__(
        self, repositorio: TrabajoPracticoRepositoryPort, permisos: PermisosDeTrabajo
    ) -> None:
        """Recibe el repositorio y los permisos."""
        self._repositorio = repositorio
        self._permisos = permisos

    async def execute(self, pedido: PedidoDeEntrega) -> TrabajoPractico:
        """Agrega la entrega y devuelve el trabajo."""
        trabajo = await self._permisos.para_editar(pedido)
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


class AnularEntregaUseCase:
    """Una entrega deja de contar en una comisión."""

    def __init__(
        self,
        repositorio: TrabajoPracticoRepositoryPort,
        permisos: PermisosDeTrabajo,
        reloj: Reloj,
    ) -> None:
        """Recibe el repositorio, los permisos y el reloj."""
        self._repositorio = repositorio
        self._permisos = permisos
        self._reloj = reloj

    async def execute(self, pedido: PedidoEnComision, entrega_id: UUID) -> TrabajoPractico:
        """Anula la entrega solo en esa comisión; no borra nada y no se deshace (INV-TP-17)."""
        trabajo = await self._permisos.para_modificar(pedido)
        trabajo.aplicacion_en(pedido.comision_id)
        await self._permisos.exigir_destino(pedido, trabajo)
        trabajo.anular_entrega(
            entrega_id, pedido.comision_id, pedido.docente_id, self._reloj.ahora()
        )
        await self._repositorio.guardar(trabajo)
        return trabajo
