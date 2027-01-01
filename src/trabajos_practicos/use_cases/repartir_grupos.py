"""Casos de uso sobre quién evalúa a cada grupo (`RF-29`)."""

from __future__ import annotations

from uuid import UUID

from src.trabajos_practicos.entities.grupos_de_la_comision import GruposDeLaComision
from src.trabajos_practicos.entities.ports.evaluacion_repository_port import (
    EvaluacionRepositoryPort,
)
from src.trabajos_practicos.use_cases.grupos_service import GruposService
from src.trabajos_practicos.use_cases.pedidos import PedidoDeDocentes, PedidoSobreGrupo


class AsignarDocentesUseCase:
    """Dice quiénes evalúan a un grupo, en todas sus entregas o en una sola."""

    def __init__(self, grupos: GruposService, evaluaciones: EvaluacionRepositoryPort) -> None:
        """Recibe el servicio de grupos y el repositorio de evaluaciones."""
        self._grupos = grupos
        self._evaluaciones = evaluaciones

    async def execute(self, pedido: PedidoDeDocentes) -> GruposDeLaComision:
        """Reemplaza a los docentes del grupo o, con `entrega_id`, a los de esa entrega.

        Con esa entrega cerrada levanta `EntregaCerrada`.
        """
        grupos, asignacion = await self._grupos.del_grupo(pedido), pedido.asignacion()
        if asignacion.entrega_id is not None:
            evaluacion = await self._evaluaciones.obtener(pedido.grupo_id, asignacion.entrega_id)
            evaluacion.exigir_sin_cerrar()
        await self._grupos.guardar(grupos.asignar(pedido.grupo_id, asignacion))
        return grupos


class QuitarCambioDeDocentesUseCase:
    """Una entrega vuelve a los docentes del grupo."""

    def __init__(self, grupos: GruposService, evaluaciones: EvaluacionRepositoryPort) -> None:
        """Recibe el servicio de grupos y el repositorio de evaluaciones."""
        self._grupos = grupos
        self._evaluaciones = evaluaciones

    async def execute(self, pedido: PedidoSobreGrupo, entrega_id: UUID) -> GruposDeLaComision:
        """Quita el cambio de esa entrega; si no tenía, no pasa nada. Cerrada, levanta."""
        grupos = await self._grupos.del_grupo(pedido)
        (await self._evaluaciones.obtener(pedido.grupo_id, entrega_id)).exigir_sin_cerrar()
        await self._grupos.guardar(grupos.quitar_cambio(pedido.grupo_id, entrega_id))
        return grupos
