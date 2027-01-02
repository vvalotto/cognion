"""Router FastAPI de los grupos de una comisión y sus integrantes (`RF-28`)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status

from src.trabajos_practicos.frameworks.api.pedidos import (
    pedido_de_armar,
    pedido_de_cambio_de_grupo,
    pedido_de_sumar,
    pedido_en_comision,
)
from src.trabajos_practicos.frameworks.api.schemas import GruposResponse
from src.trabajos_practicos.frameworks.dependencies import get_grupos_controller
from src.trabajos_practicos.interface_adapters.controllers.grupos_controller import (
    GruposController,
)
from src.trabajos_practicos.interface_adapters.presenters.grupos_presenter import GruposSalida
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoDeArmar,
    PedidoDeCambioDeGrupo,
    PedidoDeSumar,
    PedidoEnComision,
)

router = APIRouter(tags=["trabajos_practicos"])


@router.get(
    "/trabajos-practicos/{trabajo_id}/comisiones/{comision_id}/grupos",
    response_model=GruposResponse,
)
async def consultar_grupos(
    pedido: PedidoEnComision = Depends(pedido_en_comision),
    controller: GruposController = Depends(get_grupos_controller),
) -> GruposSalida:
    """Los grupos de la comisión y quiénes no tienen, para sus docentes."""
    return await controller.consultar(pedido)


@router.post(
    "/trabajos-practicos/{trabajo_id}/comisiones/{comision_id}/grupos",
    response_model=GruposResponse,
    status_code=status.HTTP_201_CREATED,
)
async def armar_grupo(
    pedido: PedidoDeArmar = Depends(pedido_de_armar),
    controller: GruposController = Depends(get_grupos_controller),
) -> GruposSalida:
    """Arma un grupo con estudiantes sin grupo; queda último en la lista.

    409 `ya_tiene_grupo` si alguno está en otro; 409 `evaluacion_empezada` si ya hay evaluaciones.
    """
    return await controller.armar(pedido)


@router.post("/grupos/{grupo_id}/integrantes", response_model=GruposResponse)
async def sumar_estudiantes(
    pedido: PedidoDeSumar = Depends(pedido_de_sumar),
    controller: GruposController = Depends(get_grupos_controller),
) -> GruposSalida:
    """Suma estudiantes sin grupo a uno ya armado, con los mismos errores que al armarlo."""
    return await controller.sumar(pedido)


@router.post("/grupos/{grupo_id}/cambios-de-grupo", response_model=GruposResponse)
async def cambiar_de_grupo(
    pedido: PedidoDeCambioDeGrupo = Depends(pedido_de_cambio_de_grupo),
    controller: GruposController = Depends(get_grupos_controller),
) -> GruposSalida:
    """Pasa a un integrante a otro grupo de la comisión. 409 `unico_integrante` si está solo."""
    return await controller.cambiar_de_grupo(pedido)
