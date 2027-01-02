"""Casos de uso del resumen de la comisión y de lo que falta cerrar (`RF-33`)."""

from __future__ import annotations

from uuid import UUID

from src.trabajos_practicos.entities.ports.trabajo_practico_repository_port import (
    TrabajoPracticoRepositoryPort,
)
from src.trabajos_practicos.entities.resumen import Pendiente, ResumenDeLaComision, pendientes_en
from src.trabajos_practicos.use_cases.finales_service import FinalesService
from src.trabajos_practicos.use_cases.pedidos import PedidoEnComision
from src.trabajos_practicos.use_cases.permisos import PermisosDeComision


class ConsultarResumenUseCase:
    """Las notas de toda la comisión."""

    def __init__(self, finales: FinalesService) -> None:
        """Recibe el servicio de evaluaciones finales."""
        self._finales = finales

    async def execute(self, pedido: PedidoEnComision) -> ResumenDeLaComision:
        """Para un docente de la comisión; qué ve lo decide el presenter."""
        return await self._finales.resumen(pedido)


class ConsultarPendientesUseCase:
    """Qué queda sin cerrar en el trabajo práctico de una comisión."""

    def __init__(
        self,
        permisos: PermisosDeComision,
        trabajos: TrabajoPracticoRepositoryPort,
        finales: FinalesService,
    ) -> None:
        """Recibe los permisos, los trabajos y el servicio de evaluaciones finales."""
        self._permisos = permisos
        self._trabajos = trabajos
        self._finales = finales

    async def execute(self, docente_id: UUID, comision_id: UUID) -> list[Pendiente]:
        """Nada, si la comisión no tiene trabajo práctico o está todo cerrado."""
        await self._permisos.comision_del_docente(docente_id, comision_id)
        trabajo = await self._trabajos.obtener_de_la_comision(comision_id)
        if trabajo is None:
            return []
        pedido = PedidoEnComision(docente_id, trabajo.id, comision_id)
        return pendientes_en(await self._finales.resumen(pedido))
