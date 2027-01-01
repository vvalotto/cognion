"""Caso de uso para anular una entrega en una comisión (`RF-27`)."""

from __future__ import annotations

from uuid import UUID

from src.shared.entities.ports.reloj import Reloj
from src.trabajos_practicos.entities.ports.trabajo_practico_repository_port import (
    TrabajoPracticoRepositoryPort,
)
from src.trabajos_practicos.entities.trabajo_practico import TrabajoPractico
from src.trabajos_practicos.use_cases.guarda_de_nota_final import GuardaDeNotaFinal
from src.trabajos_practicos.use_cases.pedidos import PedidoEnComision
from src.trabajos_practicos.use_cases.permisos import PermisosDeTrabajo


class AnularEntregaUseCase:
    """Una entrega deja de contar en una comisión."""

    def __init__(
        self,
        repositorio: TrabajoPracticoRepositoryPort,
        permisos: PermisosDeTrabajo,
        guarda: GuardaDeNotaFinal,
        reloj: Reloj,
    ) -> None:
        """Recibe el repositorio, los permisos, la guarda de las notas finales y el reloj."""
        self._repositorio = repositorio
        self._permisos = permisos
        self._guarda = guarda
        self._reloj = reloj

    async def execute(self, pedido: PedidoEnComision, entrega_id: UUID) -> TrabajoPractico:
        """Anula la entrega solo en esa comisión; no borra nada y no se deshace (INV-TP-17).

        Levanta `NotaFinalCerrada` si algún grupo de la comisión ya la tiene.
        """
        trabajo = await self._permisos.para_modificar_en(pedido)
        await self._guarda.exigir_ninguna_en(trabajo.id, pedido.comision_id)
        trabajo.anular_entrega(
            entrega_id, pedido.comision_id, pedido.docente_id, self._reloj.ahora()
        )
        await self._repositorio.guardar(trabajo)
        return trabajo
