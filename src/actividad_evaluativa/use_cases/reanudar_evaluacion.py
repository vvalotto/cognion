"""Caso de uso: reanudación explícita de una `Evaluacion` `Suspendida` (US-3.2.2)."""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
)
from src.actividad_evaluativa.entities.errors import EvaluacionNoExiste, FueraDePeriodo
from src.actividad_evaluativa.entities.evaluacion import Evaluacion
from src.actividad_evaluativa.entities.eventos_registro import historia, para_almacenar
from src.actividad_evaluativa.entities.ports.event_store_port import EventStorePort
from src.shared.entities.ports.reloj import Reloj

AGGREGATE_TYPE_ACTIVIDAD = "ActividadEvaluativaPeriodoAbierto"
AGGREGATE_TYPE_EVALUACION = "Evaluacion"


class ReanudarEvaluacionUseCase:
    """Orquesta la transición `Suspendida → EnCurso` de una `Evaluacion` (INV-AE-11)."""

    def __init__(self, event_store: EventStorePort, reloj: Reloj) -> None:
        """Recibe el event store del BC."""
        self._event_store = event_store
        self._reloj = reloj

    async def execute(self, evaluacion_id: UUID, estudiante_id: UUID) -> Evaluacion:
        """Reanuda la evaluación, o levanta el error de dominio correspondiente.

        Levanta `EvaluacionNoExiste` si `evaluacion_id` no tiene stream o no pertenece al
        estudiante autenticado, `EvaluacionNoSuspendida`/`EvaluacionYaFinalizada` según
        INV-AE-11 (`Evaluacion.validar_para_reanudar`), `FueraDePeriodo` si la actividad ya no
        está dentro de su ventana vigente.
        """
        eventos = await self._event_store.load(AGGREGATE_TYPE_EVALUACION, evaluacion_id)
        if not eventos:
            raise EvaluacionNoExiste(evaluacion_id)

        evaluacion = Evaluacion.reconstruir(historia(eventos))
        if evaluacion.estudiante_id != estudiante_id:
            raise EvaluacionNoExiste(evaluacion_id)

        evaluacion.validar_para_reanudar()

        eventos_actividad = await self._event_store.load(
            AGGREGATE_TYPE_ACTIVIDAD, evaluacion.actividad_id
        )
        actividad = ActividadEvaluativaPeriodoAbierto.reconstruir(historia(eventos_actividad))
        fecha_apertura = actividad.fecha_apertura
        fecha_cierre = actividad.fecha_cierre

        ahora = self._reloj.ahora()
        if ahora < fecha_apertura or ahora > fecha_cierre:
            raise FueraDePeriodo(evaluacion.actividad_id, ahora)

        evento = evaluacion.reanudar(ahora)
        await self._event_store.append(
            AGGREGATE_TYPE_EVALUACION, evaluacion_id, len(eventos), [para_almacenar(evento)]
        )
        return evaluacion
