"""Caso de uso: cambiar el nombre y los pesos de un trabajo práctico."""

from __future__ import annotations

from src.trabajos_practicos.entities.ports.trabajo_practico_repository_port import (
    TrabajoPracticoRepositoryPort,
)
from src.trabajos_practicos.entities.trabajo_practico import Pesos, TrabajoPractico
from src.trabajos_practicos.use_cases.guarda_de_nota_final import GuardaDeNotaFinal
from src.trabajos_practicos.use_cases.pedidos import PedidoSobreTrabajo
from src.trabajos_practicos.use_cases.permisos import PermisosDeTrabajo


class CambiarTrabajoPracticoUseCase:
    """Cambia el nombre, los pesos o ambos; lo que llega en `None` queda como estaba."""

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

    async def execute(
        self,
        pedido: PedidoSobreTrabajo,
        nombre: str | None,
        pesos: tuple[int, int, int] | None,
    ) -> TrabajoPractico:
        """`pesos` son los porcentajes de entregas, oral y material, en ese orden.

        Cambiarlos levanta `NotaFinalCerrada` si algún grupo ya la tiene.
        """
        trabajo = await self._permisos.para_editar(pedido)
        nuevos = trabajo.pesos if pesos is None else Pesos(*pesos)
        if nuevos != trabajo.pesos:
            await self._guarda.exigir_ninguna(trabajo.id)
        trabajo.cambiar(trabajo.nombre if nombre is None else nombre, nuevos)
        await self._repositorio.guardar(trabajo)
        return trabajo
