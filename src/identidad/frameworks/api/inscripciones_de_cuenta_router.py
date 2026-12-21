"""Router FastAPI de las inscripciones de una cuenta, para el administrador (`US-13.3.2`)."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from fastapi import APIRouter, Depends, status

from src.identidad.frameworks.api.schemas import (
    AnotarseRequest,
    ComisionesParaEstudianteResponse,
    InscripcionResponse,
)
from src.identidad.frameworks.dependencies import (
    get_current_user,
    get_inscripciones_de_cuenta_controller,
    require_administrador,
)
from src.identidad.interface_adapters.controllers.inscripciones_de_cuenta_controller import (
    InscripcionesDeCuentaController,
)
from src.identidad.interface_adapters.presenters.inscripcion_presenter import (
    ComisionesParaEstudianteSalida,
    InscripcionSalida,
)
from src.shared.entities.jwt import JWTPayload

router = APIRouter(
    prefix="/cuentas/{usuario_id}",
    tags=["cuentas"],
    dependencies=[Depends(require_administrador)],
)


@dataclass(frozen=True)
class Destino:
    """A qué estudiante se mueve y a qué comisión."""

    usuario_id: UUID
    comision_id: UUID


def destino(usuario_id: UUID, body: AnotarseRequest) -> Destino:
    """El estudiante de la ruta y la comisión del cuerpo."""
    return Destino(usuario_id, body.comision_id)


@router.get("/comisiones", response_model=ComisionesParaEstudianteResponse)
async def listar_comisiones(
    usuario_id: UUID,
    controller: InscripcionesDeCuentaController = Depends(get_inscripciones_de_cuenta_controller),
) -> ComisionesParaEstudianteSalida:
    """Lo que cursa el estudiante, dónde se lo puede inscribir y lo que cursó."""
    return await controller.listar(usuario_id)


@router.post(
    "/inscripciones", response_model=InscripcionResponse, status_code=status.HTTP_201_CREATED
)
async def inscribir(
    a: Destino = Depends(destino),
    controller: InscripcionesDeCuentaController = Depends(get_inscripciones_de_cuenta_controller),
) -> InscripcionSalida:
    """Inscribe al estudiante en una comisión abierta."""
    return await controller.inscribir(a.usuario_id, a.comision_id)


@router.post("/inscripciones/cambio", response_model=InscripcionResponse)
async def cambiar_de_comision(
    a: Destino = Depends(destino),
    usuario: JWTPayload = Depends(get_current_user),
    controller: InscripcionesDeCuentaController = Depends(get_inscripciones_de_cuenta_controller),
) -> InscripcionSalida:
    """Pasa al estudiante a otra comisión de una materia que cursa."""
    return await controller.cambiar(a.usuario_id, a.comision_id, usuario.usuario_id)
