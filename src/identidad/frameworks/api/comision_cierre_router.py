"""Rutas para cerrar y reabrir una comisión (`US-MF-04a`)."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from fastapi import APIRouter, Depends

from src.identidad.frameworks.api.schemas import ComisionResponse
from src.identidad.frameworks.dependencies import (
    get_comision_cierre_controller,
    get_current_user,
    require_docente,
)
from src.identidad.interface_adapters.controllers.comision_cierre_controller import (
    ComisionCierreController,
)
from src.identidad.interface_adapters.presenters.identidad_presenter import ComisionSalida
from src.shared.entities.jwt import JWTPayload

router = APIRouter(
    prefix="/comisiones", tags=["identidad"], dependencies=[Depends(require_docente)]
)


@dataclass(frozen=True)
class _Cierre:
    """El controller y el docente que pide cerrar o reabrir, resueltos como una sola dependencia."""

    controller: ComisionCierreController
    docente_id: UUID


def _cierre(
    usuario: JWTPayload = Depends(get_current_user),
    controller: ComisionCierreController = Depends(get_comision_cierre_controller),
) -> _Cierre:
    """Junta el controller y el id del docente del JWT."""
    return _Cierre(controller, usuario.usuario_id)


@router.post("/{comision_id}/cerrar", response_model=ComisionResponse)
async def cerrar_comision(comision_id: UUID, cierre: _Cierre = Depends(_cierre)) -> ComisionSalida:
    """Cierra la comisión; solo un docente asignado.

    403 si no está asignado, 404 si no existe, 409 si ya estaba cerrada y 422 si está
    deshabilitada o si tiene evaluaciones o sesiones en vivo sin terminar (con las cantidades).
    """
    return await cierre.controller.cerrar(comision_id, cierre.docente_id)


@router.post("/{comision_id}/reabrir", response_model=ComisionResponse)
async def reabrir_comision(comision_id: UUID, cierre: _Cierre = Depends(_cierre)) -> ComisionSalida:
    """Reabre una comisión cerrada; solo un docente asignado.

    403 si no está asignado, 404 si no existe, 409 si no estaba cerrada y 422 si está
    deshabilitada o si algún inscripto ya cursa la materia en otra comisión abierta (con quiénes).
    """
    return await cierre.controller.reabrir(comision_id, cierre.docente_id)
