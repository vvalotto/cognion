"""Caso de uso: el Docente elimina una actividad de período abierto sin uso (`US-MF-02`)."""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
)
from src.actividad_evaluativa.entities.eliminacion import (
    admite_aviso_de_eliminacion,
    eliminar_actividad,
)
from src.actividad_evaluativa.entities.errors import ActividadNoExiste
from src.actividad_evaluativa.entities.eventos_registro import historia, para_almacenar
from src.actividad_evaluativa.entities.ports.actividad_query_port import ActividadQueryPort
from src.actividad_evaluativa.entities.ports.event_store_port import EventStorePort
from src.actividad_evaluativa.entities.ports.materia_consulta_port import MateriaConsultaPort
from src.actividad_evaluativa.entities.ports.notificacion_port import NotificacionPort
from src.actividad_evaluativa.use_cases.verificar_autorizacion_comision import (
    VerificarAutorizacionComisionService,
)
from src.shared.entities.ports.reloj import Reloj

AGGREGATE_TYPE = "ActividadEvaluativaPeriodoAbierto"


class EliminarActividadUseCase:
    """Orquesta la eliminación lógica y, si se pide, el aviso a los estudiantes."""

    def __init__(
        self,
        event_store: EventStorePort,
        actividad_query: ActividadQueryPort,
        materia_consulta: MateriaConsultaPort,
        notificacion: NotificacionPort,
        autorizacion: VerificarAutorizacionComisionService,
        reloj: Reloj,
    ) -> None:
        """Recibe el event store, la consulta de actividades y los puertos del aviso."""
        self._event_store = event_store
        self._actividad_query = actividad_query
        self._materia_consulta = materia_consulta
        self._notificacion = notificacion
        self._autorizacion = autorizacion
        self._reloj = reloj

    async def execute(
        self, actividad_id: UUID, avisar_estudiantes: bool, docente_id: UUID | None = None
    ) -> None:
        """Agrega el evento de eliminación y avisa si se pidió y todavía tiene sentido.

        Levanta `ActividadNoExiste`, `MateriaNoAutorizada` (como el cierre; `None` =
        Administrador) y `ActividadConEvaluaciones`. Un fallo de envío no deshace nada.
        """
        eventos = await self._event_store.load(AGGREGATE_TYPE, actividad_id)
        if not eventos:
            raise ActividadNoExiste(actividad_id)
        actividad = ActividadEvaluativaPeriodoAbierto.reconstruir(historia(eventos))

        await self._autorizacion.verificar_materia(docente_id, actividad.materia_id)

        ahora = self._reloj.ahora()
        evento = eliminar_actividad(
            actividad, await self._cantidad_de_evaluaciones(actividad_id), ahora
        )
        await self._event_store.append(
            AGGREGATE_TYPE, actividad_id, len(eventos), [para_almacenar(evento)]
        )

        if avisar_estudiantes and admite_aviso_de_eliminacion(actividad, ahora):
            materia = await self._materia_consulta.obtener(actividad.materia_id)
            await self._notificacion.notificar_eliminacion(
                actividad.id,
                actividad.materia_id,
                materia.nombre if materia else "",
                actividad.titulo,
                list(actividad.comisiones_ids),
            )

    async def _cantidad_de_evaluaciones(self, actividad_id: UUID) -> int:
        """Evaluaciones de la actividad, en cualquier estado."""
        resumen = await self._actividad_query.obtener(actividad_id)
        if resumen is None:
            return 0
        return resumen.cantidad_evaluaciones_activas + resumen.cantidad_evaluaciones_finalizadas
