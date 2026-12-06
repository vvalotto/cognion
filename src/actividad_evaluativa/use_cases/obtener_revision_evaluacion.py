"""Caso de uso: query de revisión completa de una `Evaluacion` `Finalizada` (US-3.2.3, RF-13)."""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.entities.errors import EvaluacionNoExiste, EvaluacionNoFinalizada
from src.actividad_evaluativa.entities.evaluacion import (
    EstadoEvaluacion,
    Evaluacion,
)
from src.actividad_evaluativa.entities.eventos_registro import historia
from src.actividad_evaluativa.entities.ports.event_store_port import EventStorePort
from src.actividad_evaluativa.entities.ports.pregunta_consulta_port import PreguntaConsultaPort
from src.actividad_evaluativa.entities.pregunta_asignada import PreguntaAsignada
from src.actividad_evaluativa.entities.revision_evaluacion import (
    DetallePreguntaRevision,
    RevisionEvaluacion,
)

AGGREGATE_TYPE_EVALUACION = "Evaluacion"


class ObtenerRevisionEvaluacionUseCase:
    """Compone el detalle por pregunta y el resumen de una `Evaluacion` ya `Finalizada`.

    Query pura — no muta `Evaluacion` ni emite eventos (`BC-actividad-evaluativa-modelo.md`
    §4). Vive separado de los comandos sobre `Evaluacion` (`EvaluacionesController`) en su
    propio `RevisionController`: separación command/query por responsabilidad.
    """

    def __init__(
        self,
        pregunta_consulta: PreguntaConsultaPort,
        event_store: EventStorePort,
    ) -> None:
        """Recibe el puerto de consulta a Banco de Preguntas y el event store."""
        self._pregunta_consulta = pregunta_consulta
        self._event_store = event_store

    async def execute(
        self, evaluacion_id: UUID, usuario_id: UUID, verificar_propietario: bool = True
    ) -> RevisionEvaluacion:
        """Arma la revisión, o levanta el error de dominio correspondiente.

        Levanta `EvaluacionNoExiste` si `evaluacion_id` no tiene stream, o si no pertenece al
        `usuario_id` autenticado y `verificar_propietario` es `True` (caso Estudiante).
        `verificar_propietario=False` (caso Docente, `US-ADJ-44`) omite ese chequeo — el
        drill-down de Analytics no exige pertenencia Docente↔Materia, mismo precedente de RBAC
        por rol ya aplicado en `US-4.2.1` (`docs/design/domain/BC-analytics-modelo.md` §4).
        `EvaluacionNoFinalizada` si `Evaluacion.estado` no es `Finalizada` (RF-13: nunca antes
        de finalizar).
        """
        eventos = await self._event_store.load(AGGREGATE_TYPE_EVALUACION, evaluacion_id)
        if not eventos:
            raise EvaluacionNoExiste(evaluacion_id)

        evaluacion = Evaluacion.reconstruir(historia(eventos))
        if verificar_propietario and evaluacion.estudiante_id != usuario_id:
            raise EvaluacionNoExiste(evaluacion_id)

        if evaluacion.estado is not EstadoEvaluacion.FINALIZADA:
            raise EvaluacionNoFinalizada(evaluacion_id)

        detalle = [
            await self._detalle_de(evaluacion, pregunta_asignada)
            for pregunta_asignada in evaluacion.preguntas_asignadas
        ]
        cantidad_correctas = sum(1 for fila in detalle if fila.es_correcta)

        return RevisionEvaluacion(
            evaluacion_id=evaluacion_id,
            cantidad_preguntas=len(detalle),
            cantidad_correctas=cantidad_correctas,
            cantidad_incorrectas=len(detalle) - cantidad_correctas,
            detalle=detalle,
            actividad_id=evaluacion.actividad_id,
            estudiante_id=evaluacion.estudiante_id,
            finalizada_en=evaluacion.finalizada_en,
        )

    async def _detalle_de(
        self, evaluacion: Evaluacion, pregunta_asignada: PreguntaAsignada
    ) -> DetallePreguntaRevision:
        """Arma el detalle de una `PreguntaAsignada` — respuesta vigente + corrección si falló.

        Una pregunta sin `Respuesta` cuenta como incorrecta (`es_correcta=False`) y siempre
        expone la respuesta correcta, mismo tratamiento que una respondida mal (decisión de
        diseño de `US-3.2.3`, ver spec).
        """
        respuesta = evaluacion.respuesta_vigente_de(pregunta_asignada.pregunta_id)
        detalle_correccion = await self._pregunta_consulta.obtener_detalle_correccion(
            pregunta_asignada.pregunta_id
        )
        es_correcta = respuesta is not None and respuesta.es_correcta
        como_texto = detalle_correccion.como_texto

        return DetallePreguntaRevision(
            pregunta_id=pregunta_asignada.pregunta_id,
            orden=pregunta_asignada.orden,
            texto=detalle_correccion.texto,
            respondida=respuesta is not None,
            contenido_propio=respuesta.contenido if respuesta is not None else None,
            es_correcta=es_correcta,
            contenido_correcto=(None if es_correcta else detalle_correccion.contenido_correcto),
            opciones=detalle_correccion.opciones,
            texto_propio=(
                como_texto(respuesta.contenido)
                if respuesta is not None and como_texto is not None
                else None
            ),
            texto_correcto=(
                como_texto(detalle_correccion.contenido_correcto)
                if not es_correcta and como_texto is not None
                else None
            ),
        )
