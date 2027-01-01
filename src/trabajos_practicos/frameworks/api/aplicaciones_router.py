"""Router FastAPI del uso de un trabajo práctico en las comisiones (`RF-27`)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status

from src.trabajos_practicos.frameworks.api.pedidos import pedido_en_comision, pedido_para_destino
from src.trabajos_practicos.frameworks.api.schemas import (
    AnularEntregaRequest,
    TrabajoPracticoResponse,
)
from src.trabajos_practicos.frameworks.dependencies import get_aplicaciones_controller
from src.trabajos_practicos.interface_adapters.controllers.aplicaciones_controller import (
    AplicacionesController,
)
from src.trabajos_practicos.interface_adapters.presenters.trabajo_practico_presenter import (
    TrabajoPracticoSalida,
)
from src.trabajos_practicos.use_cases.pedidos import PedidoEnComision

router = APIRouter(prefix="/trabajos-practicos/{trabajo_id}", tags=["trabajos_practicos"])


@router.post(
    "/aplicaciones", response_model=TrabajoPracticoResponse, status_code=status.HTTP_201_CREATED
)
async def aplicar_a_comision(
    pedido: PedidoEnComision = Depends(pedido_para_destino),
    controller: AplicacionesController = Depends(get_aplicaciones_controller),
) -> TrabajoPracticoSalida:
    """Usa el mismo trabajo en otra comisión de la materia, a la que el docente está asignado.

    409 `comision_con_trabajo` si ya tiene uno; 422 si es de otra materia o no está abierta.
    """
    return await controller.aplicar(pedido)


@router.post("/copias", response_model=TrabajoPracticoResponse, status_code=status.HTTP_201_CREATED)
async def copiar_trabajo_practico(
    pedido: PedidoEnComision = Depends(pedido_para_destino),
    controller: AplicacionesController = Depends(get_aplicaciones_controller),
) -> TrabajoPracticoSalida:
    """Crea un trabajo nuevo con las mismas entregas y rúbricas; devuelve la copia."""
    return await controller.copiar(pedido)


@router.post(
    "/aplicaciones/{comision_id}/anulaciones",
    response_model=TrabajoPracticoResponse,
    status_code=status.HTTP_201_CREATED,
)
async def anular_entrega(
    body: AnularEntregaRequest,
    pedido: PedidoEnComision = Depends(pedido_en_comision),
    controller: AplicacionesController = Depends(get_aplicaciones_controller),
) -> TrabajoPracticoSalida:
    """La entrega deja de contar en esa comisión; no se deshace. 409 si ya estaba anulada."""
    return await controller.anular(pedido, body.entrega_id)
