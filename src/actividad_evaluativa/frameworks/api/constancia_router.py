"""Router FastAPI de la constancia en PDF de una evaluación finalizada (`US-MF-03`, RF-13)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Response, status

from src.actividad_evaluativa.frameworks.dependencies import (
    get_constancia_controller,
    get_current_user,
    require_estudiante,
)
from src.actividad_evaluativa.interface_adapters.controllers.constancia_controller import (
    ConstanciaController,
)
from src.shared.entities.jwt import JWTPayload

router = APIRouter(prefix="/evaluaciones", tags=["actividad_evaluativa"])


@router.get(
    "/{evaluacion_id}/constancia",
    response_class=Response,
    responses={status.HTTP_200_OK: {"content": {"application/pdf": {}}}},
    status_code=status.HTTP_200_OK,
    dependencies=[Depends(require_estudiante)],
)
async def obtener_constancia(
    evaluacion_id: UUID,
    usuario: JWTPayload = Depends(get_current_user),
    controller: ConstanciaController = Depends(get_constancia_controller),
) -> Response:
    """Devuelve la constancia en PDF de la evaluación finalizada del estudiante.

    Solo el estudiante dueño (el docente recibe 403). 404 si no existe o no es suya; 422 si todavía
    no fue finalizada. El nombre del archivo viaja en `Content-Disposition`.
    """
    salida = await controller.obtener_constancia(evaluacion_id, usuario.usuario_id)
    return Response(
        content=salida.contenido,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{salida.nombre_archivo}"'},
    )
