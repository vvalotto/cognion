"""Router FastAPI de la eliminación de actividades que nadie inició (`US-MF-02`)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, status

from src.actividad_evaluativa.frameworks.api.schemas import EliminarActividadRequest
from src.actividad_evaluativa.frameworks.dependencies import (
    get_current_user,
    get_eliminacion_controller,
    require_docente,
)
from src.actividad_evaluativa.interface_adapters.controllers.eliminacion_controller import (
    EliminacionController,
)
from src.shared.entities.jwt import JWTPayload

router = APIRouter(tags=["actividad_evaluativa"])


@router.post(
    "/actividades/{actividad_id}/eliminar",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_docente)],
)
async def eliminar_actividad(
    actividad_id: UUID,
    body: EliminarActividadRequest,
    usuario: JWTPayload = Depends(get_current_user),
    controller: EliminacionController = Depends(get_eliminacion_controller),
) -> None:
    """Elimina una actividad sin evaluaciones; 404/422/403 si se rechaza.

    403 si el Docente no tiene ninguna Comisión asignada en la materia de la actividad.
    """
    await controller.eliminar_actividad(actividad_id, body.avisar_estudiantes, usuario.usuario_id)


@router.post(
    "/sesiones-en-vivo/{sesion_id}/eliminar",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_docente)],
)
async def eliminar_sesion_en_vivo(
    sesion_id: UUID,
    usuario: JWTPayload = Depends(get_current_user),
    controller: EliminacionController = Depends(get_eliminacion_controller),
) -> None:
    """Elimina una sesión que nunca se inició; 404/422/403 si se rechaza.

    403 si el Docente no está asignado a la Comisión de la sesión.
    """
    await controller.eliminar_sesion(sesion_id, usuario.usuario_id)
