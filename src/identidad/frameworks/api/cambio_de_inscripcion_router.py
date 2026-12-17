"""Router FastAPI para dejar la materia y cambiar de comisión (`US-13.2.3`)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, status

from src.identidad.frameworks.api.schemas import AnotarseRequest, InscripcionResponse
from src.identidad.frameworks.dependencies import (
    get_cambio_de_inscripcion_controller,
    get_current_user,
    require_estudiante,
)
from src.identidad.interface_adapters.controllers.cambio_de_inscripcion_controller import (
    CambioDeInscripcionController,
)
from src.identidad.interface_adapters.presenters.inscripcion_presenter import InscripcionSalida
from src.shared.entities.jwt import JWTPayload

router = APIRouter(
    prefix="/identidad/estudiante/inscripciones",
    tags=["identidad"],
    dependencies=[Depends(require_estudiante)],
)


@router.post("/cambio", response_model=InscripcionResponse)
async def cambiar_de_comision(
    body: AnotarseRequest,
    usuario: JWTPayload = Depends(get_current_user),
    controller: CambioDeInscripcionController = Depends(get_cambio_de_inscripcion_controller),
) -> InscripcionSalida:
    """Pasa al Estudiante autenticado a otra comisión de una materia que cursa."""
    return await controller.cambiar(usuario.usuario_id, body.comision_id)


@router.delete("/{comision_id}", status_code=status.HTTP_204_NO_CONTENT)
async def dejar_la_materia(
    comision_id: UUID,
    usuario: JWTPayload = Depends(get_current_user),
    controller: CambioDeInscripcionController = Depends(get_cambio_de_inscripcion_controller),
) -> None:
    """Da de baja la inscripción del Estudiante autenticado en una comisión abierta."""
    await controller.dejar(usuario.usuario_id, comision_id)
