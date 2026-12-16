"""Caso de uso: inicio de una `Evaluacion` con set aleatorio fijo (US-3.1.3, RF-12)."""

from __future__ import annotations

import random
from uuid import UUID

from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
)
from src.actividad_evaluativa.entities.errors import (
    ActividadNoExiste,
    ActividadSinPreguntasSuficientes,
    ComisionCerrada,
    ConcurrenciaOptimistaError,
    EstudianteFueraDeLaActividad,
    EstudianteNoExiste,
    FueraDePeriodo,
)
from src.actividad_evaluativa.entities.evaluacion import Evaluacion
from src.actividad_evaluativa.entities.eventos_registro import historia, para_almacenar
from src.actividad_evaluativa.entities.ports.estudiante_consulta_port import (
    EstudianteConsultaPort,
)
from src.actividad_evaluativa.entities.ports.event_store_port import EventStorePort
from src.actividad_evaluativa.entities.ports.pregunta_consulta_port import PreguntaConsultaPort
from src.shared.entities.ports.reloj import Reloj

AGGREGATE_TYPE_ACTIVIDAD = "ActividadEvaluativaPeriodoAbierto"
AGGREGATE_TYPE_EVALUACION = "Evaluacion"


class IniciarEvaluacionUseCase:
    """Orquesta el inicio (o la reconexión idempotente) de la `Evaluacion` de un Estudiante."""

    def __init__(
        self,
        estudiante_consulta: EstudianteConsultaPort,
        pregunta_consulta: PreguntaConsultaPort,
        event_store: EventStorePort,
        reloj: Reloj,
    ) -> None:
        """Recibe los puertos de consulta a Identidad/Banco de Preguntas y el event store."""
        self._estudiante_consulta = estudiante_consulta
        self._pregunta_consulta = pregunta_consulta
        self._event_store = event_store
        self._reloj = reloj

    async def execute(self, actividad_id: UUID, estudiante_id: UUID) -> tuple[Evaluacion, bool]:
        """Inicia la evaluación, o retoma la existente sin generar un set nuevo (INV-AE-05/06).

        Devuelve `(evaluacion, True)` si esta invocación creó una `Evaluacion` nueva, o
        `(evaluacion, False)` si ya existía una `EnCurso` y se reutilizó tal cual — incluida la
        `Evaluacion` creada por una invocación concurrente que ganó la carrera al insertar el primer
        evento (`US-ADJ-11`). Levanta `EstudianteNoExiste` si el actor no es un Estudiante válido,
        `ActividadNoExiste` si `actividad_id` no tiene stream, `EstudianteFueraDeLaActividad` (403,
        `US-RT-02`) si no tiene inscripción activa en ninguna de sus comisiones y no la había
        empezado — antes que cualquier otra regla—,
        `FueraDePeriodo` si `ahora` no está dentro de la ventana vigente de la actividad (o está
        cerrada manualmente) y `ComisionCerrada` (422, `US-MF-04a`) si sus inscripciones en las
        comisiones de la actividad son todas en comisiones cerradas; retomar una evaluación ya
        iniciada no se bloquea.
        """
        if not await self._estudiante_consulta.existe(estudiante_id):
            raise EstudianteNoExiste(estudiante_id)

        eventos_actividad = await self._event_store.load(AGGREGATE_TYPE_ACTIVIDAD, actividad_id)
        if not eventos_actividad:
            raise ActividadNoExiste(actividad_id)

        actividad = ActividadEvaluativaPeriodoAbierto.reconstruir(historia(eventos_actividad))
        evaluacion_id = Evaluacion.id_para(actividad_id, estudiante_id)
        eventos_evaluacion = await self._event_store.load(AGGREGATE_TYPE_EVALUACION, evaluacion_id)
        inscripciones = await self._estudiante_consulta.inscripciones(estudiante_id)
        comisiones = actividad.comisiones_ids
        if not inscripciones.puede_abrir(comisiones, empezada=bool(eventos_evaluacion)):
            raise EstudianteFueraDeLaActividad(actividad_id)
        materia_id = actividad.materia_id
        cantidad_preguntas = actividad.cantidad_preguntas

        ahora = self._reloj.ahora()
        if not actividad.esta_abierta(ahora):
            raise FueraDePeriodo(actividad_id, ahora)

        if eventos_evaluacion:
            return Evaluacion.reconstruir(historia(eventos_evaluacion)), False

        if not inscripciones.puede_rendir(comisiones):
            raise ComisionCerrada(inscripciones.comision_de(comisiones))

        ids_disponibles = await self._pregunta_consulta.listar_ids_activas_por_materia(
            materia_id, actividad.unidad_tematica, actividad.tema
        )
        if len(ids_disponibles) < cantidad_preguntas:
            raise ActividadSinPreguntasSuficientes(
                actividad_id, cantidad_preguntas, len(ids_disponibles)
            )
        muestra = random.sample(ids_disponibles, k=cantidad_preguntas)
        preguntas_asignadas = Evaluacion.armar_preguntas_asignadas(muestra)

        evaluacion, evento = Evaluacion.crear(
            actividad_id, estudiante_id, preguntas_asignadas, ahora
        )
        try:
            await self._event_store.append(
                AGGREGATE_TYPE_EVALUACION, evaluacion.id, 0, [para_almacenar(evento)]
            )
        except ConcurrenciaOptimistaError:
            # Otra invocación concurrente (mismo Estudiante, misma Actividad) ganó la carrera
            # de insertar el primer evento -- releer y devolver esa Evaluacion en vez de
            # propagar el error (INV-AE-05/06, idempotencia real ante escrituras concurrentes,
            # no solo secuenciales).
            eventos_evaluacion = await self._event_store.load(
                AGGREGATE_TYPE_EVALUACION, evaluacion.id
            )
            return Evaluacion.reconstruir(historia(eventos_evaluacion)), False

        return evaluacion, True
