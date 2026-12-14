"""Caso de uso: una comisión puntual, con la autorización del Docente que consulta."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.comision_con_nombres import ComisionConNombres
from src.identidad.entities.ports.comision_repository_port import ComisionRepositoryPort
from src.identidad.entities.ports.nombre_usuario_query_port import NombreUsuarioQueryPort
from src.identidad.use_cases._nombres_de_cierre import con_nombres
from src.identidad.use_cases.autorizacion_comision import obtener_comision_accesible


class ObtenerComisionUseCase:
    """Devuelve una comisión validando que exista y que el Docente esté asignado a ella."""

    def __init__(
        self, comision_repository: ComisionRepositoryPort, nombre_query: NombreUsuarioQueryPort
    ) -> None:
        """Recibe el repositorio de comisiones y la consulta de nombres."""
        self._comision_repository = comision_repository
        self._nombre_query = nombre_query

    async def execute(
        self, comision_id: UUID, docente_id: UUID | None = None
    ) -> ComisionConNombres:
        """Devuelve la comisión; `ComisionNoExiste` si no existe.

        `ComisionNoAutorizada` (`US-ADJ-57`) si `docente_id` no es `None` y no está asignado a
        esta comisión.
        """
        comision = await obtener_comision_accesible(
            self._comision_repository, comision_id, docente_id
        )
        return await con_nombres(comision, self._nombre_query)
