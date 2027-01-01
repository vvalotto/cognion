"""Router FastAPI para evaluar a los grupos (`RF-30`)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends

from src.trabajos_practicos.frameworks.api.pedidos import (
    pedido_de_evaluacion,
    pedido_de_marca,
    pedido_de_observacion,
    pedido_en_comision,
)
from src.trabajos_practicos.frameworks.api.schemas_de_evaluacion import (
    EvaluacionDeEntregaResponse,
    TableroResponse,
)
from src.trabajos_practicos.frameworks.dependencies import (
    get_evaluaciones_controller,
    get_tablero_controller,
)
from src.trabajos_practicos.interface_adapters.controllers.evaluaciones_controller import (
    EvaluacionesController,
)
from src.trabajos_practicos.interface_adapters.controllers.tablero_controller import (
    TableroController,
)
from src.trabajos_practicos.interface_adapters.presenters.evaluacion_presenter import (
    EvaluacionSalida,
)
from src.trabajos_practicos.interface_adapters.presenters.tablero_presenter import TableroSalida
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoDeEvaluacion,
    PedidoDeMarca,
    PedidoDeObservacion,
    PedidoEnComision,
)

router = APIRouter(tags=["trabajos_practicos"])


@router.get(
    "/trabajos-practicos/{trabajo_id}/comisiones/{comision_id}/entregas/{entrega_id}/tablero",
    response_model=TableroResponse,
)
async def consultar_tablero(
    entrega_id: UUID,
    pedido: PedidoEnComision = Depends(pedido_en_comision),
    controller: TableroController = Depends(get_tablero_controller),
) -> TableroSalida:
    """Los grupos de la comisión, cuáles le tocan a quien consulta y en qué está cada uno."""
    return await controller.consultar(pedido, entrega_id)


@router.get(
    "/grupos/{grupo_id}/entregas/{entrega_id}/evaluacion",
    response_model=EvaluacionDeEntregaResponse,
)
async def consultar_evaluacion(
    pedido: PedidoDeEvaluacion = Depends(pedido_de_evaluacion),
    controller: EvaluacionesController = Depends(get_evaluaciones_controller),
) -> EvaluacionSalida:
    """La rúbrica con lo que marcó quien consulta y quiénes ya confirmaron, sin lo que pusieron."""
    return await controller.consultar(pedido)


@router.put(
    "/grupos/{grupo_id}/entregas/{entrega_id}/evaluacion/criterios/{criterio_id}",
    response_model=EvaluacionDeEntregaResponse,
)
async def marcar_criterio(
    pedido: PedidoDeMarca = Depends(pedido_de_marca),
    controller: EvaluacionesController = Depends(get_evaluaciones_controller),
) -> EvaluacionSalida:
    """Marca un criterio; repetirlo no cambia nada. 409 `rubrica_cambiada` si ya no existe."""
    return await controller.marcar(pedido)


@router.put(
    "/grupos/{grupo_id}/entregas/{entrega_id}/evaluacion/observacion",
    response_model=EvaluacionDeEntregaResponse,
)
async def anotar_observacion(
    pedido: PedidoDeObservacion = Depends(pedido_de_observacion),
    controller: EvaluacionesController = Depends(get_evaluaciones_controller),
) -> EvaluacionSalida:
    """Guarda la observación, que solo ven los docentes."""
    return await controller.anotar(pedido)


@router.post(
    "/grupos/{grupo_id}/entregas/{entrega_id}/evaluacion/confirmacion",
    response_model=EvaluacionDeEntregaResponse,
)
async def confirmar_evaluacion(
    pedido: PedidoDeEvaluacion = Depends(pedido_de_evaluacion),
    controller: EvaluacionesController = Depends(get_evaluaciones_controller),
) -> EvaluacionSalida:
    """Da por terminada la evaluación de quien consulta. 422 `criterios_sin_marcar`, con cuáles."""
    return await controller.confirmar(pedido)
