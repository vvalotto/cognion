"""Caso de uso: Docente edita el título de una actividad ya creada (`US-ADJ-10`)."""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
)
from src.actividad_evaluativa.entities.errors import ActividadNoExiste, MateriaNoAutorizada
from src.actividad_evaluativa.entities.eventos_registro import historia, para_almacenar
from src.actividad_evaluativa.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.actividad_evaluativa.entities.ports.event_store_port import EventStorePort
from src.shared.entities.ports.reloj import Reloj

AGGREGATE_TYPE = "ActividadEvaluativaPeriodoAbierto"


class ModificarTituloActividadUseCase:
    """Orquesta la edición de `titulo`.

    Sin invariantes de dominio — a diferencia de `fecha_cierre`.
    """

    def __init__(
        self, event_store: EventStorePort, comision_consulta: ComisionConsultaPort, reloj: Reloj
    ) -> None:
        """Recibe el event store del BC y el puerto de Comisión."""
        self._event_store = event_store
        self._comision_consulta = comision_consulta
        self._reloj = reloj

    async def execute(
        self, actividad_id: UUID, nuevo_titulo: str, docente_id: UUID | None = None
    ) -> ActividadEvaluativaPeriodoAbierto:
        """Edita `titulo`, sin importar si la actividad está cerrada manualmente.

        Levanta `ActividadNoExiste` si `actividad_id` no tiene stream, `MateriaNoAutorizada`
        (403) si `docente_id` no tiene ninguna Comisión asignada en la materia de la actividad
        (`US-ADJ-57`; `None` = Administrador, sin chequeo).
        """
        eventos = await self._event_store.load(AGGREGATE_TYPE, actividad_id)
        if not eventos:
            raise ActividadNoExiste(actividad_id)

        actividad = ActividadEvaluativaPeriodoAbierto.reconstruir(historia(eventos))

        if docente_id is not None and not await self._comision_consulta.esta_asignado_a_materia(
            docente_id, actividad.materia_id
        ):
            raise MateriaNoAutorizada(actividad.materia_id)

        evento = actividad.modificar_titulo(nuevo_titulo, self._reloj.ahora())
        await self._event_store.append(
            AGGREGATE_TYPE, actividad_id, len(eventos), [para_almacenar(evento)]
        )
        return actividad
