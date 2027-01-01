"""Casos de uso para evaluar a un grupo: ver lo propio, marcar, anotar y confirmar (`RF-30`)."""

from __future__ import annotations

from src.trabajos_practicos.entities.evaluacion_abierta import EvaluacionAbierta
from src.trabajos_practicos.entities.ports.trabajo_practico_repository_port import (
    TrabajoPracticoRepositoryPort,
)
from src.trabajos_practicos.use_cases.evaluaciones_service import EvaluacionesService
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoDeEvaluacion,
    PedidoDeMarca,
    PedidoDeObservacion,
)


class ConsultarEvaluacionUseCase:
    """La evaluación de quien consulta."""

    def __init__(self, evaluaciones: EvaluacionesService) -> None:
        """Recibe el servicio de evaluaciones."""
        self._evaluaciones = evaluaciones

    async def execute(self, pedido: PedidoDeEvaluacion) -> EvaluacionAbierta:
        """Devuelve la evaluación; levanta `NoEvaluaAlGrupo` si el grupo no le toca."""
        abierta = await self._evaluaciones.para_consultar(pedido)
        abierta.exigir_que_me_toque()
        return abierta


class MarcarCriterioUseCase:
    """Marca un criterio; antes o después de confirmar."""

    def __init__(self, evaluaciones: EvaluacionesService) -> None:
        """Recibe el servicio de evaluaciones."""
        self._evaluaciones = evaluaciones

    async def execute(self, pedido: PedidoDeMarca) -> EvaluacionAbierta:
        """Guarda el valor; levanta `RubricaCambiada` si el criterio ya no existe."""
        abierta = await self._evaluaciones.para_modificar(pedido)
        abierta.marcar(*pedido.marca())
        await self._evaluaciones.guardar(abierta)
        return abierta


class AnotarObservacionUseCase:
    """Guarda la observación, que solo ven los docentes."""

    def __init__(self, evaluaciones: EvaluacionesService) -> None:
        """Recibe el servicio de evaluaciones."""
        self._evaluaciones = evaluaciones

    async def execute(self, pedido: PedidoDeObservacion) -> EvaluacionAbierta:
        """Reemplaza la observación."""
        abierta = await self._evaluaciones.para_modificar(pedido)
        abierta.anotar(pedido.texto)
        await self._evaluaciones.guardar(abierta)
        return abierta


class ConfirmarEvaluacionUseCase:
    """Da por terminada la evaluación de un docente."""

    def __init__(
        self, evaluaciones: EvaluacionesService, trabajos: TrabajoPracticoRepositoryPort
    ) -> None:
        """Recibe el servicio de evaluaciones y el repositorio de trabajos."""
        self._evaluaciones = evaluaciones
        self._trabajos = trabajos

    async def execute(self, pedido: PedidoDeEvaluacion) -> EvaluacionAbierta:
        """Confirma; la primera vez deja fija la rúbrica de la entrega en todas las comisiones."""
        abierta = await self._evaluaciones.para_confirmar(pedido)
        ya_estaba_fija = abierta.entrega.rubrica_fija
        abierta.confirmar()
        if not ya_estaba_fija:
            await self._trabajos.guardar(abierta.grupos.trabajo)
        await self._evaluaciones.guardar(abierta)
        return abierta
