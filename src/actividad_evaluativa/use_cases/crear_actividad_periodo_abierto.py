"""Caso de uso: alta de una `ActividadEvaluativaPeriodoAbierto` (US-3.1.2, RF-11)."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
)
from src.actividad_evaluativa.entities.errors import (
    ComisionesRequeridas,
    PreguntasInsuficientes,
)
from src.actividad_evaluativa.entities.eventos import ActividadEvaluativaCreada
from src.actividad_evaluativa.entities.eventos_registro import para_almacenar
from src.actividad_evaluativa.entities.ports.event_store_port import EventStorePort
from src.actividad_evaluativa.entities.ports.materia_consulta_port import MateriaConsultaPort
from src.actividad_evaluativa.entities.ports.notificacion_port import NotificacionPort
from src.actividad_evaluativa.entities.ports.pregunta_consulta_port import PreguntaConsultaPort
from src.actividad_evaluativa.use_cases._materia_activa import exigir_materia_activa
from src.actividad_evaluativa.use_cases.verificar_autorizacion_comision import (
    VerificarAutorizacionComisionService,
)
from src.shared.entities.ports.reloj import Reloj

AGGREGATE_TYPE = "ActividadEvaluativaPeriodoAbierto"


class CrearActividadPeriodoAbiertoUseCase:
    """Orquesta la creación de la actividad y su persistencia en el event store del BC."""

    def __init__(
        self,
        materia_consulta: MateriaConsultaPort,
        pregunta_consulta: PreguntaConsultaPort,
        event_store: EventStorePort,
        notificacion: NotificacionPort,
        autorizacion: VerificarAutorizacionComisionService,
        reloj: Reloj,
    ) -> None:
        """Recibe los puertos de consulta a Banco de Preguntas/Identidad, el event store.

        Recibe también Notificaciones y el servicio de autorización por Comisión.
        """
        self._materia_consulta = materia_consulta
        self._pregunta_consulta = pregunta_consulta
        self._event_store = event_store
        self._notificacion = notificacion
        self._autorizacion = autorizacion
        self._reloj = reloj

    async def execute(
        self,
        materia_id: UUID,
        fecha_apertura: datetime,
        fecha_cierre: datetime,
        cantidad_preguntas: int,
        cantidad_intentos_permitidos: int,
        titulo: str = "",
        comisiones_ids: frozenset[UUID] | None = None,
        unidad_tematica: str | None = None,
        tema: str | None = None,
        *,
        docente_id: UUID,
    ) -> tuple[ActividadEvaluativaPeriodoAbierto, ActividadEvaluativaCreada]:
        """Crea la actividad validando INV-AE-01/02/03 y la persiste como primer evento del stream.

        Levanta `MateriaNoExiste` si `materia_id` no corresponde a ninguna `Materia`,
        `MateriaDeshabilitada` si está dada de baja (`US-RT-10`),
        `MateriaNoAutorizada` (403) si `docente_id` no tiene ninguna Comisión asignada en esa
        materia, `ComisionNoAutorizada` (403) si alguna de `comisiones_ids` no es una Comisión
        del propio Docente (`US-ADJ-57`; es obligatorio, `US-RT-08`), y
        `ComisionCerrada` (422) si alguna de `comisiones_ids` está cerrada (`US-MF-04a`) y
        `PreguntasInsuficientes` si `cantidad_preguntas` excede las preguntas activas del banco
        de esa materia (filtradas por `unidad_tematica`/`tema` si se eligieron, combinados con
        AND). `PeriodoInvalido`/`CantidadIntentosInvalida` se validan en el aggregate
        (INV-AE-02/03). Al final, después de confirmar la persistencia del evento, dispara
        `NotificacionPort.notificar_apertura(...)` (`US-5.1.2`, RF-14) — un fallo de envío no
        revierte ni afecta la respuesta de esta operación.

        Devuelve la actividad y el evento `ActividadEvaluativaCreada`; el controller descarta el
        evento.
        """
        materia = await exigir_materia_activa(self._materia_consulta, materia_id)

        await self._autorizacion.verificar_materia(docente_id, materia_id)
        if not comisiones_ids:
            raise ComisionesRequeridas
        for comision_id in comisiones_ids:
            await self._autorizacion.verificar_comision(docente_id, comision_id)
            await self._autorizacion.verificar_abierta(comision_id)

        cantidad_disponible = await self._pregunta_consulta.contar_activas_por_materia(
            materia_id, unidad_tematica, tema
        )
        if cantidad_preguntas > cantidad_disponible:
            raise PreguntasInsuficientes(cantidad_preguntas, cantidad_disponible)

        actividad, evento = ActividadEvaluativaPeriodoAbierto.crear(
            materia_id=materia_id,
            fecha_apertura=fecha_apertura,
            fecha_cierre=fecha_cierre,
            cantidad_preguntas=cantidad_preguntas,
            cantidad_intentos_permitidos=cantidad_intentos_permitidos,
            titulo=titulo,
            comisiones_ids=comisiones_ids,
            unidad_tematica=unidad_tematica,
            tema=tema,
            ahora=self._reloj.ahora(),
        )

        await self._persistir_creacion(evento)

        await self._notificacion.notificar_apertura(
            actividad.id,
            actividad.materia_id,
            materia.nombre,
            actividad.titulo,
            actividad.fecha_apertura,
            actividad.fecha_cierre,
            list(actividad.comisiones_ids),
        )

        return actividad, evento

    async def _persistir_creacion(self, evento: ActividadEvaluativaCreada) -> None:
        """Guarda `ActividadEvaluativaCreada` como primer evento del stream."""
        await self._event_store.append(
            AGGREGATE_TYPE, evento.actividad_id, 0, [para_almacenar(evento)]
        )
