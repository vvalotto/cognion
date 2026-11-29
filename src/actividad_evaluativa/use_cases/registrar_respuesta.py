"""Caso de uso: confirmación de una respuesta con persistencia atómica (US-3.2.1, RF-13)."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
)
from src.actividad_evaluativa.entities.errors import EvaluacionNoExiste, FueraDePeriodo
from src.actividad_evaluativa.entities.evaluacion import Evaluacion, Respuesta
from src.actividad_evaluativa.entities.eventos_registro import historia, para_almacenar
from src.actividad_evaluativa.entities.ports.event_store_port import EventStorePort
from src.actividad_evaluativa.entities.ports.pregunta_consulta_port import PreguntaConsultaPort
from src.shared.entities.ports.reloj import Reloj

AGGREGATE_TYPE_ACTIVIDAD = "ActividadEvaluativaPeriodoAbierto"
AGGREGATE_TYPE_EVALUACION = "Evaluacion"


class RegistrarRespuestaUseCase:
    """Orquesta la confirmación atómica de una `Respuesta` sobre una `Evaluacion` `EnCurso`."""

    def __init__(
        self,
        pregunta_consulta: PreguntaConsultaPort,
        event_store: EventStorePort,
        reloj: Reloj,
    ) -> None:
        """Recibe el puerto de consulta a Banco de Preguntas y el event store."""
        self._pregunta_consulta = pregunta_consulta
        self._event_store = event_store
        self._reloj = reloj

    async def execute(
        self,
        evaluacion_id: UUID,
        estudiante_id: UUID,
        pregunta_id: UUID,
        contenido: dict[str, Any],
    ) -> Respuesta:
        """Registra la respuesta, o levanta el error de dominio correspondiente.

        Levanta `EvaluacionNoExiste` si `evaluacion_id` no tiene stream o no pertenece al
        estudiante autenticado, `FueraDePeriodo` si la actividad ya no está vigente,
        `PreguntaNoAsignada`/`IntentosAgotados`/`EvaluacionSuspendida`/`EvaluacionYaFinalizada`
        según INV-AE-07/08/12 (`Evaluacion.registrar_respuesta`), y `RespuestaConFormaInvalida`
        si la forma de `contenido` no es la de la pregunta (no se registra ni consume un intento).
        """
        eventos_evaluacion = await self._event_store.load(AGGREGATE_TYPE_EVALUACION, evaluacion_id)
        if not eventos_evaluacion:
            raise EvaluacionNoExiste(evaluacion_id)

        evaluacion = Evaluacion.reconstruir(historia(eventos_evaluacion))
        if evaluacion.estudiante_id != estudiante_id:
            raise EvaluacionNoExiste(evaluacion_id)

        eventos_actividad = await self._event_store.load(
            AGGREGATE_TYPE_ACTIVIDAD, evaluacion.actividad_id
        )
        actividad = ActividadEvaluativaPeriodoAbierto.reconstruir(historia(eventos_actividad))
        fecha_apertura = actividad.fecha_apertura
        fecha_cierre = actividad.fecha_cierre
        cantidad_intentos_permitidos = actividad.cantidad_intentos_permitidos

        ahora = self._reloj.ahora()
        if ahora < fecha_apertura or ahora > fecha_cierre:
            raise FueraDePeriodo(evaluacion.actividad_id, ahora)

        evaluacion.validar_para_registrar_respuesta(pregunta_id, cantidad_intentos_permitidos)
        correccion = await self._pregunta_consulta.corregir(pregunta_id, contenido)
        evento = evaluacion.registrar_respuesta(
            pregunta_id, cantidad_intentos_permitidos, contenido, correccion.es_correcta, ahora
        )
        await self._event_store.append(
            AGGREGATE_TYPE_EVALUACION,
            evaluacion_id,
            len(eventos_evaluacion),
            [para_almacenar(evento)],
        )

        return evaluacion.respuestas[-1]
