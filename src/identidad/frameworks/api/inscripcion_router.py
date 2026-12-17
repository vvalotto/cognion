"""Router FastAPI de la inscripción por autoservicio del Estudiante (`US-13.2.2`)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, status

from src.identidad.frameworks.api.schemas import (
    AnotarseRequest,
    ComisionesParaEstudianteResponse,
    InscripcionResponse,
)
from src.identidad.frameworks.dependencies import (
    get_cambio_de_inscripcion_controller,
    get_current_user,
    get_inscripcion_controller,
    require_estudiante,
)
from src.identidad.interface_adapters.controllers.cambio_de_inscripcion_controller import (
    CambioDeInscripcionController,
)
from src.identidad.interface_adapters.controllers.inscripcion_controller import (
    InscripcionController,
)
from src.identidad.interface_adapters.presenters.inscripcion_presenter import (
    ComisionesParaEstudianteSalida,
    InscripcionSalida,
)
from src.shared.entities.jwt import JWTPayload

router = APIRouter(
    prefix="/identidad/estudiante",
    tags=["identidad"],
    dependencies=[Depends(require_estudiante)],
)


@router.get("/comisiones", response_model=ComisionesParaEstudianteResponse)
async def listar_comisiones(
    usuario: JWTPayload = Depends(get_current_user),
    controller: InscripcionController = Depends(get_inscripcion_controller),
) -> ComisionesParaEstudianteSalida:
    """Devuelve lo que cursa el Estudiante autenticado y las comisiones en que se puede anotar."""
    return await controller.listar(usuario.usuario_id)


@router.post(
    "/inscripciones", response_model=InscripcionResponse, status_code=status.HTTP_201_CREATED
)
async def anotarse(
    body: AnotarseRequest,
    usuario: JWTPayload = Depends(get_current_user),
    controller: InscripcionController = Depends(get_inscripcion_controller),
) -> InscripcionSalida:
    """Anota al Estudiante autenticado en una comisión abierta."""
    return await controller.anotarse(usuario.usuario_id, body.comision_id)


@router.post("/inscripciones/cambio", response_model=InscripcionResponse)
async def cambiar_de_comision(
    body: AnotarseRequest,
    usuario: JWTPayload = Depends(get_current_user),
    controller: CambioDeInscripcionController = Depends(get_cambio_de_inscripcion_controller),
) -> InscripcionSalida:
    """Pasa al Estudiante autenticado a otra comisión de una materia que cursa."""
    return await controller.cambiar(usuario.usuario_id, body.comision_id)


@router.delete("/inscripciones/{comision_id}", status_code=status.HTTP_204_NO_CONTENT)
async def dejar_la_materia(
    comision_id: UUID,
    usuario: JWTPayload = Depends(get_current_user),
    controller: CambioDeInscripcionController = Depends(get_cambio_de_inscripcion_controller),
) -> None:
    """Da de baja la inscripción del Estudiante autenticado en una comisión abierta."""
    await controller.dejar(usuario.usuario_id, comision_id)
