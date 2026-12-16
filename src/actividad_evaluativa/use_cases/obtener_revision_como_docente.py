"""Caso de uso: un Docente pide la revisión de una evaluación de su comisión (`US-RT-08`)."""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
)
from src.actividad_evaluativa.entities.errors import EvaluacionNoAutorizada, EvaluacionNoExiste
from src.actividad_evaluativa.entities.evaluacion import Evaluacion
from src.actividad_evaluativa.entities.eventos_registro import historia
from src.actividad_evaluativa.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.actividad_evaluativa.entities.ports.estudiante_consulta_port import (
    EstudianteConsultaPort,
)
from src.actividad_evaluativa.entities.ports.event_store_port import EventStorePort
from src.actividad_evaluativa.entities.revision_evaluacion import RevisionEvaluacion
from src.actividad_evaluativa.use_cases.obtener_revision_evaluacion import (
    AGGREGATE_TYPE_EVALUACION,
    ObtenerRevisionEvaluacionUseCase,
)

AGGREGATE_TYPE_ACTIVIDAD = "ActividadEvaluativaPeriodoAbierto"


class ObtenerRevisionComoDocenteUseCase:
    """Entrega la revisión solo si el Docente tiene una comisión de la actividad con ese alumno.

    La comprobación va antes de leer la revisión: un docente ajeno no se entera ni de si la
    evaluación terminó (`ACT-PR-04`, drill-down de `US-ADJ-44` limitado a lo propio).
    """

    def __init__(
        self,
        revision: ObtenerRevisionEvaluacionUseCase,
        event_store: EventStorePort,
        estudiante_consulta: EstudianteConsultaPort,
        comision_consulta: ComisionConsultaPort,
    ) -> None:
        """Recibe la revisión que compone el detalle y los puertos para decidir el acceso."""
        self._revision = revision
        self._event_store = event_store
        self._estudiante_consulta = estudiante_consulta
        self._comision_consulta = comision_consulta

    async def execute(self, evaluacion_id: UUID, docente_id: UUID) -> RevisionEvaluacion:
        """Arma la revisión de `evaluacion_id` para `docente_id`.

        Levanta `EvaluacionNoExiste` si no hay evaluación y `EvaluacionNoAutorizada` (403) si el
        docente no está asignado a ninguna comisión de la actividad en la que el estudiante tenga
        o haya tenido inscripción.
        """
        eventos = await self._event_store.load(AGGREGATE_TYPE_EVALUACION, evaluacion_id)
        if not eventos:
            raise EvaluacionNoExiste(evaluacion_id)
        evaluacion = Evaluacion.reconstruir(historia(eventos))
        for comision_id in await self._comisiones_de_la_rendicion(evaluacion):
            if await self._comision_consulta.esta_asignado_a_comision(docente_id, comision_id):
                return await self._revision.execute(
                    evaluacion_id, docente_id, verificar_propietario=False
                )
        raise EvaluacionNoAutorizada(evaluacion_id)

    async def _comisiones_de_la_rendicion(self, evaluacion: Evaluacion) -> frozenset[UUID]:
        """Comisiones de la actividad en las que el estudiante tiene o tuvo inscripción."""
        eventos = await self._event_store.load(AGGREGATE_TYPE_ACTIVIDAD, evaluacion.actividad_id)
        if not eventos:
            return frozenset()
        actividad = ActividadEvaluativaPeriodoAbierto.reconstruir(historia(eventos))
        inscripciones = await self._estudiante_consulta.inscripciones(evaluacion.estudiante_id)
        return actividad.comisiones_ids & inscripciones.comisiones_en_las_que_estuvo()
