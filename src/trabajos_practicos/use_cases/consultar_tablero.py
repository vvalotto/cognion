"""Caso de uso del tablero: cómo va cada grupo de la comisión en una entrega."""

from __future__ import annotations

from uuid import UUID

from src.trabajos_practicos.entities.ports.evaluacion_repository_port import (
    EvaluacionRepositoryPort,
)
from src.trabajos_practicos.entities.tablero import Tablero
from src.trabajos_practicos.use_cases.grupos_service import GruposService
from src.trabajos_practicos.use_cases.pedidos import PedidoEnComision


class ConsultarTableroUseCase:
    """Los grupos de una entrega, con su estado para quien consulta."""

    def __init__(self, grupos: GruposService, evaluaciones: EvaluacionRepositoryPort) -> None:
        """Recibe el servicio de grupos y el repositorio de evaluaciones."""
        self._grupos = grupos
        self._evaluaciones = evaluaciones

    async def execute(self, pedido: PedidoEnComision, entrega_id: UUID) -> Tablero:
        """El tablero, para un docente de la comisión; también si está cerrada o anulada."""
        grupos = await self._grupos.para_consultar(pedido)
        entrega = grupos.trabajo.entrega(entrega_id)
        evaluaciones = await self._evaluaciones.listar([g.id for g in grupos.grupos], entrega.id)
        return Tablero(grupos, entrega.id, evaluaciones)
