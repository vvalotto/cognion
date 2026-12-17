"""Router FastAPI de autoregistro de cuentas sin invitación (`US-ADJ-41`, `US-13.2.1`)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status

from src.identidad.frameworks.api.schemas import (
    AutoregistrarDocenteRequest,
    AutoregistrarEstudianteRequest,
    AutoregistroResponse,
)
from src.identidad.frameworks.dependencies import get_autoregistro_controller
from src.identidad.interface_adapters.controllers.autoregistro_controller import (
    AutoregistroController,
)
from src.identidad.interface_adapters.presenters.identidad_presenter import AutoregistroSalida

router = APIRouter(prefix="/identidad/autoregistro", tags=["identidad"])


@router.post("/docente", response_model=AutoregistroResponse, status_code=status.HTTP_201_CREATED)
async def autoregistrar_docente(
    body: AutoregistrarDocenteRequest,
    controller: AutoregistroController = Depends(get_autoregistro_controller),
) -> AutoregistroSalida:
    """Crea una cuenta de Docente activa de inmediato; endpoint público, sin JWT.

    Responde 409 si el email ya está registrado, o 422 si `password` no cumple INV-ID-11
    (ampliada, `US-ADJ-36`).
    """
    return await controller.autoregistrar_docente(body.nombre, body.email, body.password)


@router.post(
    "/estudiante", response_model=AutoregistroResponse, status_code=status.HTTP_201_CREATED
)
async def autoregistrar_estudiante(
    body: AutoregistrarEstudianteRequest,
    controller: AutoregistroController = Depends(get_autoregistro_controller),
) -> AutoregistroSalida:
    """Crea una cuenta de Estudiante activa de inmediato y sin inscripciones; público, sin JWT.

    Responde 409 si el email ya está registrado, o 422 si `password` no cumple INV-ID-11
    (ampliada, `US-ADJ-36`).
    """
    return await controller.autoregistrar_estudiante(body.nombre, body.email, body.password)
