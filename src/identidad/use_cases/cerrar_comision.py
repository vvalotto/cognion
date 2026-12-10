"""Caso de uso: el docente cierra una comisión cuyos estudiantes terminaron de cursar (`US-MF-04a`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.comision_con_nombres import ComisionConNombres
from src.identidad.entities.errors import ComisionConTrabajoEnCurso
from src.identidad.entities.ports.comision_query_port import ComisionQueryPort
from src.identidad.entities.ports.comision_repository_port import ComisionRepositoryPort
from src.identidad.entities.ports.evaluacion_consulta_port import EvaluacionConsultaPort
from src.identidad.entities.ports.nombre_usuario_query_port import NombreUsuarioQueryPort
from src.identidad.use_cases._nombres_de_cierre import con_nombres
from src.identidad.use_cases.autorizacion_comision import exigir_docente_asignado
from src.shared.entities.ports.reloj import Reloj


class CerrarComisionUseCase:
    """Cierra la comisión si el docente está asignado y no queda trabajo en curso."""

    def __init__(
        self,
        comision_repositorio: ComisionRepositoryPort,
        comision_query: ComisionQueryPort,
        evaluacion_consulta: EvaluacionConsultaPort,
        nombre_query: NombreUsuarioQueryPort,
        reloj: Reloj,
    ) -> None:
        """Recibe el repositorio, la consulta de estudiantes, el puerto de trabajo, los nombres y el reloj."""
        self._comision_repositorio = comision_repositorio
        self._comision_query = comision_query
        self._evaluacion_consulta = evaluacion_consulta
        self._nombre_query = nombre_query
        self._reloj = reloj

    async def execute(self, comision_id: UUID, docente_id: UUID) -> ComisionConNombres:
        """Cierra `comision_id` y registra quién y cuándo.

        Lanza `ComisionNoExiste` (404), `ComisionNoAutorizada` (403) si el docente no está
        asignado, `ComisionDeshabilitada` (422), `ComisionYaCerrada` (409) o
        `ComisionConTrabajoEnCurso` (422, con las cantidades) si queda algo sin terminar: evaluaciones,
        sesiones en vivo o actividades abiertas o programadas (`US-RT-03`).
        """
        comision = await exigir_docente_asignado(
            self._comision_repositorio, comision_id, docente_id
        )
        comision.exigir_cerrable()

        estudiantes = await self._comision_query.listar_estudiantes(comision_id)
        ahora = self._reloj.ahora()
        trabajo = await self._evaluacion_consulta.trabajo_en_curso(
            comision_id, comision.materia_id, [e.id for e in estudiantes], ahora
        )
        if trabajo.hay:
            raise ComisionConTrabajoEnCurso(
                comision_id, trabajo.evaluaciones, trabajo.sesiones, trabajo.actividades
            )

        comision.cerrar(docente_id, ahora)
        await self._comision_repositorio.actualizar(comision)
        return await con_nombres(comision, self._nombre_query)
