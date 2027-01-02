"""Router FastAPI de los trabajos prácticos del estudiante (`RF-34`).

Quién es sale siempre de la sesión: ningún pedido recibe un estudiante ni un grupo (`RNF-SEG-2`).
"""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends

from src.shared.entities.jwt import JWTPayload
from src.trabajos_practicos.frameworks.api.schemas_de_mis_trabajos import (
    MiTrabajoEnListaResponse,
    MiTrabajoResponse,
)
from src.trabajos_practicos.frameworks.dependencies import (
    get_mis_trabajos_controller,
    require_estudiante,
)
from src.trabajos_practicos.interface_adapters.controllers.mis_trabajos_controller import (
    MisTrabajosController,
)
from src.trabajos_practicos.interface_adapters.presenters.mis_trabajos_presenter import (
    MiTrabajoEnListaSalida,
    MiTrabajoSalida,
)

router = APIRouter(prefix="/mis-trabajos-practicos", tags=["trabajos_practicos"])


@router.get("", response_model=list[MiTrabajoEnListaResponse])
async def listar_mis_trabajos(
    usuario: JWTPayload = Depends(require_estudiante),
    controller: MisTrabajosController = Depends(get_mis_trabajos_controller),
) -> list[MiTrabajoEnListaSalida]:
    """Los de las comisiones donde tiene la inscripción activa, abiertas o cerradas."""
    return await controller.listar(usuario.usuario_id)


@router.get("/{trabajo_id}", response_model=MiTrabajoResponse)
async def ver_mi_trabajo(
    trabajo_id: UUID,
    usuario: JWTPayload = Depends(require_estudiante),
    controller: MisTrabajosController = Depends(get_mis_trabajos_controller),
) -> MiTrabajoSalida:
    """Su grupo, las notas cerradas y su nota final. 404 si no lo cursa, exista o no."""
    return await controller.ver(usuario.usuario_id, trabajo_id)
