"""Router FastAPI para revisar, cerrar y reabrir la entrega de un grupo (`RF-31`)."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from src.trabajos_practicos.frameworks.api.pedidos import pedido_de_cierre, pedido_de_evaluacion
from src.trabajos_practicos.frameworks.api.schemas_de_revision import RevisionResponse
from src.trabajos_practicos.frameworks.dependencies import get_revision_controller
from src.trabajos_practicos.interface_adapters.controllers.revision_controller import (
    RevisionController,
)
from src.trabajos_practicos.interface_adapters.presenters.revision_presenter import RevisionSalida
from src.trabajos_practicos.use_cases.pedidos import PedidoDeCierre, PedidoDeEvaluacion

router = APIRouter(tags=["trabajos_practicos"])


@router.get("/grupos/{grupo_id}/entregas/{entrega_id}/revision", response_model=RevisionResponse)
async def consultar_revision(
    pedido: PedidoDeEvaluacion = Depends(pedido_de_evaluacion),
    controller: RevisionController = Depends(get_revision_controller),
) -> RevisionSalida:
    """La nota y de dónde sale; hasta que se cierre, solo para quien la evalúa y ya confirmó."""
    return await controller.consultar(pedido)


@router.post("/grupos/{grupo_id}/entregas/{entrega_id}/cierre", response_model=RevisionResponse)
async def cerrar_entrega(
    pedido: PedidoDeCierre = Depends(pedido_de_cierre),
    controller: RevisionController = Depends(get_revision_controller),
) -> RevisionSalida:
    """Cierra con la nota que se vio. 403 `falta_tu_evaluacion`; 409 `nota_cambiada`."""
    return await controller.cerrar(pedido)


@router.post("/grupos/{grupo_id}/entregas/{entrega_id}/reapertura", response_model=RevisionResponse)
async def reabrir_entrega(
    pedido: PedidoDeEvaluacion = Depends(pedido_de_evaluacion),
    controller: RevisionController = Depends(get_revision_controller),
) -> RevisionSalida:
    """Reabre para corregir; el grupo deja de ver la nota. 409 si no estaba cerrada."""
    return await controller.reabrir(pedido)
