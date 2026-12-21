"""Caso de uso: el docente reabre una comisión cerrada (`US-MF-04a`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.comision_con_nombres import ComisionConNombres
from src.identidad.entities.ports.comision_repository_port import ComisionRepositoryPort
from src.identidad.entities.ports.conflicto_de_apertura_port import ConflictoDeAperturaPort
from src.identidad.entities.ports.nombre_usuario_query_port import NombreUsuarioQueryPort
from src.identidad.use_cases._conflicto_de_apertura import exigir_sin_estudiantes_en_otra
from src.identidad.use_cases._nombres_de_cierre import con_nombres
from src.identidad.use_cases.autorizacion_comision import exigir_docente_asignado
from src.shared.entities.ports.reloj import Reloj


class ReabrirComisionUseCase:
    """Reabre la comisión si el docente está asignado a ella."""

    def __init__(
        self,
        comision_repositorio: ComisionRepositoryPort,
        nombre_query: NombreUsuarioQueryPort,
        reloj: Reloj,
        conflictos: ConflictoDeAperturaPort,
    ) -> None:
        """Recibe comisiones, nombres, reloj y el control de inscriptos en otra comisión."""
        self._comision_repositorio = comision_repositorio
        self._nombre_query = nombre_query
        self._reloj = reloj
        self._conflictos = conflictos

    async def execute(self, comision_id: UUID, docente_id: UUID) -> ComisionConNombres:
        """Reabre `comision_id` y registra quién y cuándo.

        Lanza `ComisionNoExiste` (404), `ComisionNoAutorizada` (403), `ComisionDeshabilitada`
        (422), `ComisionNoCerrada` (409) o `ComisionConEstudiantesEnOtra` (422).
        """
        comision = await exigir_docente_asignado(
            self._comision_repositorio, comision_id, docente_id
        )
        comision.reabrir(docente_id, self._reloj.ahora())
        await exigir_sin_estudiantes_en_otra(self._conflictos, comision)
        await self._comision_repositorio.actualizar(comision)
        return await con_nombres(comision, self._nombre_query)
