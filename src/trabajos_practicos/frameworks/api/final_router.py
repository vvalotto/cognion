"""Router FastAPI de la entrega final y la nota final de un grupo (`RF-32`, `RF-33`)."""

from __future__ import annotations

from fastapi import APIRouter, Depends

from src.trabajos_practicos.frameworks.api.pedidos import pedido_en_comision, pedido_sobre_grupo
from src.trabajos_practicos.frameworks.api.pedidos_de_final import (
    pedido_de_ausencia,
    pedido_de_cierre_final,
    pedido_de_material,
    pedido_de_oral,
    pedido_de_presencia,
)
from src.trabajos_practicos.frameworks.api.schemas_de_final import (
    FinalResponse,
    GrupoDelTableroFinalResponse,
)
from src.trabajos_practicos.frameworks.dependencies import (
    get_carga_final_controller,
    get_final_controller,
)
from src.trabajos_practicos.interface_adapters.controllers.final_controller import (
    CargaFinalController,
    FinalController,
)
from src.trabajos_practicos.interface_adapters.presenters.final_presenter import (
    FinalSalida,
    GrupoDelTableroFinalSalida,
)
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoDeAusencia,
    PedidoDeCierreFinal,
    PedidoDeMaterial,
    PedidoDeOral,
    PedidoEnComision,
    PedidoSobreGrupo,
)

router = APIRouter(tags=["trabajos_practicos"])


@router.get(
    "/trabajos-practicos/{trabajo_id}/comisiones/{comision_id}/final/tablero",
    response_model=list[GrupoDelTableroFinalResponse],
)
async def consultar_tablero_final(
    pedido: PedidoEnComision = Depends(pedido_en_comision),
    controller: FinalController = Depends(get_final_controller),
) -> list[GrupoDelTableroFinalSalida]:
    """Cómo va la nota final de cada grupo de la comisión."""
    return await controller.tablero(pedido)


@router.get("/grupos/{grupo_id}/final", response_model=FinalResponse)
async def consultar_final(
    pedido: PedidoSobreGrupo = Depends(pedido_sobre_grupo),
    controller: FinalController = Depends(get_final_controller),
) -> FinalSalida:
    """Material, oral, qué falta y notas; las que todavía no se pueden ver no se mandan."""
    return await controller.consultar(pedido)


@router.put("/grupos/{grupo_id}/final/material", response_model=FinalResponse)
async def evaluar_material(
    pedido: PedidoDeMaterial = Depends(pedido_de_material),
    controller: CargaFinalController = Depends(get_carga_final_controller),
) -> FinalSalida:
    """Califica el material del grupo. 409 `nota_final_cerrada`."""
    return await controller.evaluar_material(pedido)


@router.put("/grupos/{grupo_id}/final/orales/{estudiante_id}", response_model=FinalResponse)
async def poner_oral(
    pedido: PedidoDeOral = Depends(pedido_de_oral),
    controller: CargaFinalController = Depends(get_carga_final_controller),
) -> FinalSalida:
    """Pone la nota de quien consulta. 404 si el estudiante no integra el grupo."""
    return await controller.poner_oral(pedido)


@router.put("/grupos/{grupo_id}/final/ausencias/{estudiante_id}", response_model=FinalResponse)
async def marcar_ausencia(
    pedido: PedidoDeAusencia = Depends(pedido_de_ausencia),
    controller: CargaFinalController = Depends(get_carga_final_controller),
) -> FinalSalida:
    """Marca que el estudiante faltó al oral: su nota final es 4."""
    return await controller.marcar_ausencia(pedido)


@router.delete("/grupos/{grupo_id}/final/ausencias/{estudiante_id}", response_model=FinalResponse)
async def quitar_ausencia(
    pedido: PedidoDeAusencia = Depends(pedido_de_presencia),
    controller: CargaFinalController = Depends(get_carga_final_controller),
) -> FinalSalida:
    """Quita la ausencia; vuelve su cálculo."""
    return await controller.marcar_ausencia(pedido)


@router.post("/grupos/{grupo_id}/final/cierre", response_model=FinalResponse)
async def cerrar_final(
    pedido: PedidoDeCierreFinal = Depends(pedido_de_cierre_final),
    controller: FinalController = Depends(get_final_controller),
) -> FinalSalida:
    """Cierra con las notas que se vieron. 409 `notas_pendientes` o `nota_cambiada`."""
    return await controller.cerrar(pedido)


@router.post("/grupos/{grupo_id}/final/reapertura", response_model=FinalResponse)
async def reabrir_final(
    pedido: PedidoSobreGrupo = Depends(pedido_sobre_grupo),
    controller: FinalController = Depends(get_final_controller),
) -> FinalSalida:
    """Reabre para corregir; los estudiantes dejan de ver su nota. 409 si no estaba cerrada."""
    return await controller.reabrir(pedido)
