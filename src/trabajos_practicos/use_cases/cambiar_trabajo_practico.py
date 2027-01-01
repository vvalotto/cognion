"""Caso de uso: cambiar el nombre y los pesos de un trabajo práctico."""

from __future__ import annotations

from src.trabajos_practicos.entities.ports.trabajo_practico_repository_port import (
    TrabajoPracticoRepositoryPort,
)
from src.trabajos_practicos.entities.trabajo_practico import Pesos, TrabajoPractico
from src.trabajos_practicos.use_cases.pedidos import PedidoSobreTrabajo
from src.trabajos_practicos.use_cases.permisos import PermisosDeTrabajo


class CambiarTrabajoPracticoUseCase:
    """Cambia el nombre, los pesos o ambos; lo que llega en `None` queda como estaba."""

    def __init__(
        self, repositorio: TrabajoPracticoRepositoryPort, permisos: PermisosDeTrabajo
    ) -> None:
        """Recibe el repositorio y los permisos."""
        self._repositorio = repositorio
        self._permisos = permisos

    async def execute(
        self,
        pedido: PedidoSobreTrabajo,
        nombre: str | None,
        pesos: tuple[int, int, int] | None,
    ) -> TrabajoPractico:
        """`pesos` son los porcentajes de entregas, oral y material, en ese orden."""
        trabajo = await self._permisos.para_editar(pedido)
        trabajo.cambiar(
            trabajo.nombre if nombre is None else nombre,
            trabajo.pesos if pesos is None else Pesos(*pesos),
        )
        await self._repositorio.guardar(trabajo)
        return trabajo
