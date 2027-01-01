"""Router FastAPI del trabajo práctico y sus entregas (`RF-27`)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, status

from src.shared.entities.jwt import JWTPayload
from src.trabajos_practicos.frameworks.api.pedidos import pedido_de_entrega, pedido_sobre_trabajo
from src.trabajos_practicos.frameworks.api.schemas import (
    CambiarTrabajoPracticoRequest,
    DefinirTrabajoPracticoRequest,
    TrabajoPracticoResponse,
    TrabajoPracticoResumenResponse,
)
from src.trabajos_practicos.frameworks.dependencies import (
    get_entregas_controller,
    get_trabajos_practicos_controller,
    require_docente,
)
from src.trabajos_practicos.interface_adapters.controllers.entregas_controller import (
    EntregasController,
)
from src.trabajos_practicos.interface_adapters.controllers.trabajos_practicos_controller import (
    TrabajosPracticosController,
)
from src.trabajos_practicos.interface_adapters.presenters.trabajo_practico_presenter import (
    TrabajoPracticoResumenSalida,
    TrabajoPracticoSalida,
)
from src.trabajos_practicos.use_cases.pedidos import PedidoDeEntrega, PedidoSobreTrabajo

router = APIRouter(prefix="/trabajos-practicos", tags=["trabajos_practicos"])


@router.get("", response_model=list[TrabajoPracticoResumenResponse])
async def listar_trabajos_practicos(
    comision_id: UUID | None = None,
    materia_id: UUID | None = None,
    usuario: JWTPayload = Depends(require_docente),
    controller: TrabajosPracticosController = Depends(get_trabajos_practicos_controller),
) -> list[TrabajoPracticoResumenSalida]:
    """El trabajo de una comisión (o lista vacía), o los de una materia.

    422 si no viene uno de los dos filtros, o si vienen ambos; 403 si no le corresponde.
    """
    return await controller.listar(usuario.usuario_id, comision_id, materia_id)


@router.post("", response_model=TrabajoPracticoResponse, status_code=status.HTTP_201_CREATED)
async def definir_trabajo_practico(
    body: DefinirTrabajoPracticoRequest,
    usuario: JWTPayload = Depends(require_docente),
    controller: TrabajosPracticosController = Depends(get_trabajos_practicos_controller),
) -> TrabajoPracticoSalida:
    """Define el trabajo de una comisión, con pesos 70/20/10 y sin entregas.

    409 `comision_con_trabajo` si ya tiene uno; 422 si está cerrada o deshabilitada.
    """
    return await controller.definir(usuario.usuario_id, body.comision_id, body.nombre)


@router.get("/{trabajo_id}", response_model=TrabajoPracticoResponse)
async def obtener_trabajo_practico(
    pedido: PedidoSobreTrabajo = Depends(pedido_sobre_trabajo),
    controller: TrabajosPracticosController = Depends(get_trabajos_practicos_controller),
) -> TrabajoPracticoSalida:
    """El trabajo completo, para un docente de la materia."""
    return await controller.obtener(pedido)


@router.patch("/{trabajo_id}", response_model=TrabajoPracticoResponse)
async def cambiar_trabajo_practico(
    body: CambiarTrabajoPracticoRequest,
    pedido: PedidoSobreTrabajo = Depends(pedido_sobre_trabajo),
    controller: TrabajosPracticosController = Depends(get_trabajos_practicos_controller),
) -> TrabajoPracticoSalida:
    """Cambia el nombre, los pesos o ambos; 422 si los pesos no suman 100."""
    pesos = body.pesos
    return await controller.cambiar(
        pedido,
        body.nombre,
        None if pesos is None else (pesos.entregas, pesos.oral, pesos.material),
    )


@router.post(
    "/{trabajo_id}/entregas",
    response_model=TrabajoPracticoResponse,
    status_code=status.HTTP_201_CREATED,
)
async def agregar_entrega(
    pedido: PedidoDeEntrega = Depends(pedido_de_entrega),
    controller: EntregasController = Depends(get_entregas_controller),
) -> TrabajoPracticoSalida:
    """Agrega una entrega al final; 422 si no tiene criterios."""
    return await controller.agregar(pedido)


@router.put("/{trabajo_id}/entregas/{entrega_id}", response_model=TrabajoPracticoResponse)
async def cambiar_entrega(
    entrega_id: UUID,
    pedido: PedidoDeEntrega = Depends(pedido_de_entrega),
    controller: EntregasController = Depends(get_entregas_controller),
) -> TrabajoPracticoSalida:
    """Cambia una entrega en todas las comisiones; 409 `rubrica_fija` si ya se evaluó con ella."""
    return await controller.cambiar(entrega_id, pedido)
