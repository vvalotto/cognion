"""Controller de la API para eliminar actividades que nadie inició (`US-MF-02`)."""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.use_cases.eliminar_actividad import EliminarActividadUseCase
from src.actividad_evaluativa.use_cases.eliminar_sesion_en_vivo import (
    EliminarSesionEnVivoUseCase,
)


class EliminacionController:
    """Adapta los pedidos de eliminación, de período abierto y de sesión en vivo."""

    def __init__(
        self,
        eliminar_actividad: EliminarActividadUseCase,
        eliminar_sesion: EliminarSesionEnVivoUseCase,
    ) -> None:
        """Recibe un caso de uso por tipo de actividad."""
        self._eliminar_actividad = eliminar_actividad
        self._eliminar_sesion = eliminar_sesion

    async def eliminar_actividad(
        self, actividad_id: UUID, avisar_estudiantes: bool, docente_id: UUID | None = None
    ) -> None:
        """Delega la eliminación de una actividad de período abierto."""
        await self._eliminar_actividad.execute(actividad_id, avisar_estudiantes, docente_id)

    async def eliminar_sesion(self, sesion_id: UUID, docente_id: UUID | None = None) -> None:
        """Delega la eliminación de una sesión en vivo."""
        await self._eliminar_sesion.execute(sesion_id, docente_id)
