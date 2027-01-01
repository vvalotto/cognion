"""Router FastAPI de quién evalúa a cada grupo (`RF-29`)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends

from src.trabajos_practicos.frameworks.api.pedidos import (
    pedido_de_docentes,
    pedido_de_docentes_en_entrega,
    pedido_sobre_grupo,
)
from src.trabajos_practicos.frameworks.api.schemas import GruposResponse
from src.trabajos_practicos.frameworks.dependencies import get_reparto_controller
from src.trabajos_practicos.interface_adapters.controllers.reparto_controller import (
    RepartoController,
)
from src.trabajos_practicos.interface_adapters.presenters.grupos_presenter import GruposSalida
from src.trabajos_practicos.use_cases.pedidos import PedidoDeDocentes, PedidoSobreGrupo

router = APIRouter(prefix="/grupos/{grupo_id}", tags=["trabajos_practicos"])


@router.put("/docentes", response_model=GruposResponse)
async def asignar_docentes(
    pedido: PedidoDeDocentes = Depends(pedido_de_docentes),
    controller: RepartoController = Depends(get_reparto_controller),
) -> GruposSalida:
    """Dice quiénes evalúan al grupo en todas las entregas; puede quedar sin nadie."""
    return await controller.asignar(pedido)


@router.put("/entregas/{entrega_id}/docentes", response_model=GruposResponse)
async def asignar_docentes_en_entrega(
    pedido: PedidoDeDocentes = Depends(pedido_de_docentes_en_entrega),
    controller: RepartoController = Depends(get_reparto_controller),
) -> GruposSalida:
    """Cambia quiénes evalúan solo esa entrega. 409 si está anulada; 422 sin docentes."""
    return await controller.asignar(pedido)


@router.delete("/entregas/{entrega_id}/docentes", response_model=GruposResponse)
async def quitar_cambio_de_docentes(
    entrega_id: UUID,
    pedido: PedidoSobreGrupo = Depends(pedido_sobre_grupo),
    controller: RepartoController = Depends(get_reparto_controller),
) -> GruposSalida:
    """La entrega vuelve a los docentes del grupo."""
    return await controller.quitar_cambio(pedido, entrega_id)
