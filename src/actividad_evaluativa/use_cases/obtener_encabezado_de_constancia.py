"""Caso de uso: reúne los datos que rodean a la evaluación en la constancia (`US-MF-03`)."""

from __future__ import annotations

from src.actividad_evaluativa.entities.constancia import EncabezadoDeConstancia
from src.actividad_evaluativa.entities.errors import ActividadNoExiste
from src.actividad_evaluativa.entities.ports.actividad_query_port import ActividadQueryPort
from src.actividad_evaluativa.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.actividad_evaluativa.entities.ports.estudiante_consulta_port import (
    EstudianteConsultaPort,
)
from src.actividad_evaluativa.entities.ports.materia_consulta_port import MateriaConsultaPort
from src.actividad_evaluativa.entities.revision_evaluacion import RevisionEvaluacion
from src.shared.entities.hora_argentina import SIN_DATO


class ObtenerEncabezadoDeConstanciaUseCase:
    """Resuelve el estudiante, su comisión, la materia y la actividad de una evaluación.

    Query pura. Si faltan el nombre de la materia o los datos del estudiante o de su comisión,
    imprime `—` en lugar de fallar: la constancia sirve igual.
    """

    def __init__(
        self,
        actividad_query: ActividadQueryPort,
        materia_consulta: MateriaConsultaPort,
        estudiante_consulta: EstudianteConsultaPort,
        comision_consulta: ComisionConsultaPort,
    ) -> None:
        """Recibe las consultas a la actividad y a los contextos vecinos."""
        self._actividad_query = actividad_query
        self._materia_consulta = materia_consulta
        self._estudiante_consulta = estudiante_consulta
        self._comision_consulta = comision_consulta

    async def execute(self, revision: RevisionEvaluacion) -> EncabezadoDeConstancia:
        """Devuelve el encabezado de la evaluación; `ActividadNoExiste` si ya no existe."""
        actividad = await self._actividad_query.obtener(revision.actividad_id)
        if actividad is None:
            raise ActividadNoExiste(revision.actividad_id)
        materia = await self._materia_consulta.obtener(actividad.materia_id)
        datos = await self._estudiante_consulta.obtener_datos(revision.estudiante_id)
        inscripciones = await self._estudiante_consulta.inscripciones(revision.estudiante_id)
        comision_id = inscripciones.comision_de(actividad.comisiones_ids)
        horario = (
            await self._comision_consulta.obtener_horario(comision_id)
            if datos is not None and comision_id is not None
            else None
        )
        return EncabezadoDeConstancia(
            estudiante=datos.nombre if datos is not None else SIN_DATO,
            email=datos.email if datos is not None else SIN_DATO,
            materia=materia.nombre if materia is not None else SIN_DATO,
            comision=horario or SIN_DATO,
            actividad=actividad.titulo,
        )
