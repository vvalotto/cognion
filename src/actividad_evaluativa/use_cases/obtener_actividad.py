"""Caso de uso: detalle de una actividad puntual (`US-3.4.4`, RF-11b)."""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.entities.errors import ActividadNoExiste
from src.actividad_evaluativa.entities.ports.actividad_query_port import (
    ActividadQueryPort,
    ActividadResumen,
)
from src.actividad_evaluativa.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.actividad_evaluativa.use_cases._autorizacion_docente import (
    exigir_docente_de_materia,
)


class ObtenerActividadUseCase:
    """Consulta de solo lectura sobre una actividad puntual, con el chequeo de pertenencia."""

    def __init__(
        self, actividad_query: ActividadQueryPort, comision_consulta: ComisionConsultaPort
    ) -> None:
        """Recibe el puerto de consulta de actividades y el puerto de Comisión."""
        self._actividad_query = actividad_query
        self._comision_consulta = comision_consulta

    async def execute(self, actividad_id: UUID, docente_id: UUID) -> ActividadResumen:
        """Devuelve el resumen de `actividad_id`.

        Levanta `ActividadNoExiste` si no está, `MateriaNoAutorizada` (403) si `docente_id` no
        tiene ninguna Comisión asignada en la materia de la actividad (`US-ADJ-57`); `None`
        siempre se comprueba (`US-RT-08`).
        """
        actividad = await self._actividad_query.obtener(actividad_id)
        if actividad is None:
            raise ActividadNoExiste(actividad_id)
        await exigir_docente_de_materia(self._comision_consulta, docente_id, actividad.materia_id)
        return actividad
