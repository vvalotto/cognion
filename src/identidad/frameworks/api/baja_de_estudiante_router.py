"""Router de la baja de un inscripto por el docente o el administrador (`US-13.3.1`)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, status

from src.identidad.frameworks.dependencies import (
    get_baja_de_estudiante_controller,
    get_current_user,
    require_docente_o_administrador,
)
from src.identidad.interface_adapters.controllers.baja_de_estudiante_controller import (
    BajaDeEstudianteController,
)
from src.shared.entities.jwt import JWTPayload
from src.shared.entities.tipo_perfil import TipoPerfil

router = APIRouter(prefix="/comisiones", tags=["identidad"])


@router.delete(
    "/{comision_id}/estudiantes/{estudiante_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(require_docente_o_administrador)],
)
async def dar_de_baja_estudiante(
    comision_id: UUID,
    estudiante_id: UUID,
    usuario: JWTPayload = Depends(get_current_user),
    controller: BajaDeEstudianteController = Depends(get_baja_de_estudiante_controller),
) -> None:
    """Da de baja a un inscripto; lo que rindió se conserva.

    403 si el Docente que llama no está asignado; 409 si no está anotado o tiene una evaluación
    sin terminar; 422 si la comisión está cerrada.
    """
    docente_id = usuario.usuario_id if usuario.rol is TipoPerfil.DOCENTE else None
    await controller.dar_de_baja(comision_id, estudiante_id, usuario.usuario_id, docente_id)
