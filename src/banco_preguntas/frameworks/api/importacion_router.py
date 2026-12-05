"""Router FastAPI de la importación de preguntas desde JSON (`US-MF-01`)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status

from src.banco_preguntas.frameworks.api.lectura_de_importacion import leer_archivo
from src.banco_preguntas.frameworks.api.schemas import (
    ImportacionRequest,
    ImportacionResponse,
    VistaPreviaImportacionResponse,
)
from src.banco_preguntas.frameworks.dependencies import (
    get_current_user,
    get_importacion_controller,
    get_vista_previa_importacion_controller,
    require_docente,
)
from src.banco_preguntas.interface_adapters.controllers.importacion_controller import (
    ImportacionController,
)
from src.banco_preguntas.interface_adapters.controllers.vista_previa_importacion_controller import (
    VistaPreviaImportacionController,
)
from src.banco_preguntas.interface_adapters.presenters.importacion_presenter import (
    ImportacionSalida,
    VistaPreviaSalida,
)
from src.shared.entities.jwt import JWTPayload

router = APIRouter(prefix="/preguntas/importacion", tags=["banco_preguntas"])


@router.post(
    "/vista-previa",
    response_model=VistaPreviaImportacionResponse,
    dependencies=[Depends(require_docente)],
)
async def previsualizar_importacion(
    body: ImportacionRequest,
    usuario: JWTPayload = Depends(get_current_user),
    consulta: VistaPreviaImportacionController = Depends(get_vista_previa_importacion_controller),
) -> VistaPreviaSalida:
    """Dice qué se importaría, sin escribir.

    Responde 200 también si el archivo se rechaza o tiene errores, 404 si el banco no existe y
    403 si el Docente no tiene ninguna Comisión asignada en la materia del banco.
    """
    return await consulta.vista_previa(
        body.banco_id, leer_archivo(body.archivo), docente_id=usuario.usuario_id
    )


@router.post(
    "",
    response_model=ImportacionResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_docente)],
)
async def importar_preguntas(
    body: ImportacionRequest,
    usuario: JWTPayload = Depends(get_current_user),
    controller: ImportacionController = Depends(get_importacion_controller),
) -> ImportacionSalida:
    """Importa las preguntas nuevas del archivo; las duplicadas se omiten.

    Responde 422 si el archivo se rechaza o alguna pregunta tiene errores (no se guarda
    ninguna), 404 si el banco no existe y 403 como la vista previa.
    """
    return await controller.importar(
        body.banco_id, leer_archivo(body.archivo), docente_id=usuario.usuario_id
    )
