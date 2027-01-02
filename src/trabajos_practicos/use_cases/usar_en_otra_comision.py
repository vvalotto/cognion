"""Casos de uso para llevar un trabajo práctico a otra comisión: el mismo, o una copia."""

from __future__ import annotations

from src.shared.entities.ports.reloj import Reloj
from src.trabajos_practicos.entities.ports.trabajo_practico_repository_port import (
    TrabajoPracticoRepositoryPort,
)
from src.trabajos_practicos.entities.trabajo_practico import TrabajoPractico
from src.trabajos_practicos.use_cases.pedidos import PedidoEnComision
from src.trabajos_practicos.use_cases.permisos import PermisosDeTrabajo


class AplicarAComisionUseCase:
    """Usa el mismo trabajo, con la misma rúbrica, en otra comisión de la materia."""

    def __init__(
        self,
        repositorio: TrabajoPracticoRepositoryPort,
        permisos: PermisosDeTrabajo,
    ) -> None:
        """Recibe el repositorio y los permisos."""
        self._repositorio = repositorio
        self._permisos = permisos

    async def execute(self, pedido: PedidoEnComision) -> TrabajoPractico:
        """Lo aplica; levanta `ComisionConTrabajo` si la comisión ya tiene uno."""
        trabajo = await self._permisos.para_modificar(pedido)
        await self._permisos.exigir_destino(pedido, trabajo)
        trabajo.aplicar_a(pedido.comision_id)
        await self._repositorio.guardar(trabajo)
        return trabajo


class CopiarTrabajoPracticoUseCase:
    """Crea un trabajo nuevo a partir de otro y lo aplica a una comisión."""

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

    async def execute(self, pedido: PedidoEnComision) -> TrabajoPractico:
        """Copia el trabajo; el original no cambia."""
        original = await self._permisos.para_consultar(pedido)
        await self._permisos.exigir_destino(pedido, original)
        copia = original.copiar(pedido.docente_id, self._reloj.ahora())
        copia.aplicar_a(pedido.comision_id)
        await self._repositorio.guardar(copia)
        return copia
