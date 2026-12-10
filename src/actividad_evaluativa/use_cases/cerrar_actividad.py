"""Caso de uso: Docente cierra una actividad manualmente antes de tiempo (RF-11b, US-3.3.2)."""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
)
from src.actividad_evaluativa.entities.errors import ActividadNoExiste, ConcurrenciaOptimistaError
from src.actividad_evaluativa.entities.eventos import ActividadEvaluativaCerrada
from src.actividad_evaluativa.entities.eventos_registro import historia, para_almacenar
from src.actividad_evaluativa.entities.ports.evaluacion_activa_query_port import (
    EvaluacionActivaQueryPort,
)
from src.actividad_evaluativa.entities.ports.event_store_port import EventStorePort
from src.actividad_evaluativa.entities.ports.materia_consulta_port import MateriaConsultaPort
from src.actividad_evaluativa.entities.ports.notificacion_port import NotificacionPort
from src.actividad_evaluativa.use_cases.finalizar_evaluacion import FinalizarEvaluacionUseCase
from src.actividad_evaluativa.use_cases.verificar_autorizacion_comision import (
    VerificarAutorizacionComisionService,
)
from src.shared.entities.ports.reloj import Reloj

AGGREGATE_TYPE = "ActividadEvaluativaPeriodoAbierto"


class CerrarActividadUseCase:
    """Orquesta el cierre manual (INV-AE-04b) y la cascada síncrona de finalización (Regla 3)."""

    def __init__(
        self,
        event_store: EventStorePort,
        evaluacion_activa_query: EvaluacionActivaQueryPort,
        finalizar_evaluacion: FinalizarEvaluacionUseCase,
        materia_consulta: MateriaConsultaPort,
        notificacion: NotificacionPort,
        autorizacion: VerificarAutorizacionComisionService,
        reloj: Reloj,
    ) -> None:
        """Recibe el event store, el read model, el Use Case en cascada y los puertos nuevos.

        `materia_consulta` y `notificacion` se agregan en `US-5.1.3` para resolver el nombre
        de la materia y disparar el email de cierre, respectivamente. `autorizacion`
        (`US-ADJ-57`) valida la pertenencia del Docente antes de cerrar.
        """
        self._event_store = event_store
        self._evaluacion_activa_query = evaluacion_activa_query
        self._finalizar_evaluacion = finalizar_evaluacion
        self._materia_consulta = materia_consulta
        self._notificacion = notificacion
        self._autorizacion = autorizacion
        self._reloj = reloj

    async def execute(
        self, actividad_id: UUID, docente_id: UUID | None = None
    ) -> ActividadEvaluativaPeriodoAbierto:
        """Cierra la actividad y finaliza de inmediato sus evaluaciones activas.

        Levanta `ActividadNoExiste` si `actividad_id` no tiene stream y `MateriaNoAutorizada`
        (403) si `docente_id` no tiene ninguna Comisión asignada en la materia de la actividad
        (`US-ADJ-57`; `None` = Administrador, sin chequeo). Cerrar una actividad ya cerrada **no
        falla** (`US-RT-03`, `ACT-DI-02`): no agrega eventos ni vuelve a avisar, y solo finaliza las
        evaluaciones que hayan quedado sin terminar. La cascada reutiliza
        `FinalizarEvaluacionUseCase` con `actor="sistema"` — mismo efecto que la Regla 2 del
        `VerificadorDeVencimientos`, disparado de inmediato — y un choque de concurrencia con una
        evaluación no corta el resto: la recoge el verificador. Al final del primer cierre, después de
        confirmar el evento, dispara `NotificacionPort.notificar_cierre(...)` (`US-5.1.3`, RF-14) —
        un fallo de envío no revierte ni afecta la respuesta.
        """
        eventos = await self._event_store.load(AGGREGATE_TYPE, actividad_id)
        if not eventos:
            raise ActividadNoExiste(actividad_id)

        actividad = ActividadEvaluativaPeriodoAbierto.reconstruir(historia(eventos))

        await self._autorizacion.verificar_materia(docente_id, actividad.materia_id)

        primer_cierre = not actividad.cerrada_manualmente
        if primer_cierre:
            evento = actividad.cerrar(self._reloj.ahora())
            await self._persistir_cierre(len(eventos), evento)

        await self._finalizar_las_de(actividad_id)

        if primer_cierre:
            await self._avisar_cierre(
                actividad.id, actividad.materia_id, actividad.titulo, actividad
            )
        return actividad

    async def _finalizar_las_de(self, actividad_id: UUID) -> None:
        """Finaliza cada evaluación no terminada de la actividad; un choque no corta las demás."""
        for item in await self._evaluacion_activa_query.listar_no_finalizadas():
            if item.actividad_id != actividad_id:
                continue
            try:
                await self._finalizar_evaluacion.execute(item.evaluacion_id, actor="sistema")
            except ConcurrenciaOptimistaError:
                continue

    async def _avisar_cierre(
        self,
        actividad_id: UUID,
        materia_id: UUID,
        titulo: str,
        actividad: ActividadEvaluativaPeriodoAbierto,
    ) -> None:
        """Avisa por correo del cierre, con el nombre de la materia."""
        materia = await self._materia_consulta.obtener(materia_id)
        await self._notificacion.notificar_cierre(
            actividad_id,
            materia_id,
            materia.nombre if materia else "",
            titulo,
            list(actividad.comisiones_ids),
        )

    async def _persistir_cierre(self, version: int, evento: ActividadEvaluativaCerrada) -> None:
        """Guarda `ActividadEvaluativaCerrada`."""
        await self._event_store.append(
            AGGREGATE_TYPE, evento.actividad_id, version, [para_almacenar(evento)]
        )
