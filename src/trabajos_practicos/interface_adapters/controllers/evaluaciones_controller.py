"""Controller de la evaluación de un docente."""

from __future__ import annotations

from src.trabajos_practicos.interface_adapters.presenters.evaluacion_presenter import (
    EvaluacionSalida,
    presentar_evaluacion,
)
from src.trabajos_practicos.use_cases.evaluar import (
    AnotarObservacionUseCase,
    ConfirmarEvaluacionUseCase,
    ConsultarEvaluacionUseCase,
    MarcarCriterioUseCase,
)
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoDeEvaluacion,
    PedidoDeMarca,
    PedidoDeObservacion,
)


class EvaluacionesController:
    """Consulta, marca, anota y confirma; devuelve siempre la evaluación propia."""

    def __init__(
        self,
        consultar: ConsultarEvaluacionUseCase,
        marcar: MarcarCriterioUseCase,
        anotar: AnotarObservacionUseCase,
        confirmar: ConfirmarEvaluacionUseCase,
    ) -> None:
        """Recibe los casos de uso."""
        self._consultar = consultar
        self._marcar = marcar
        self._anotar = anotar
        self._confirmar = confirmar

    async def consultar(self, pedido: PedidoDeEvaluacion) -> EvaluacionSalida:
        """La evaluación propia."""
        return presentar_evaluacion(await self._consultar.execute(pedido))

    async def marcar(self, pedido: PedidoDeMarca) -> EvaluacionSalida:
        """Marca un criterio."""
        return presentar_evaluacion(await self._marcar.execute(pedido))

    async def anotar(self, pedido: PedidoDeObservacion) -> EvaluacionSalida:
        """Guarda la observación."""
        return presentar_evaluacion(await self._anotar.execute(pedido))

    async def confirmar(self, pedido: PedidoDeEvaluacion) -> EvaluacionSalida:
        """Da por terminada la evaluación."""
        return presentar_evaluacion(await self._confirmar.execute(pedido))
