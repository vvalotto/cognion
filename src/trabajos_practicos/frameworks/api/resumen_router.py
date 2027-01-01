"""Router FastAPI del resumen de la comisión y de lo que falta cerrar (`RF-33`)."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Response, status

from src.shared.entities.jwt import JWTPayload
from src.trabajos_practicos.frameworks.api.pedidos import pedido_en_comision
from src.trabajos_practicos.frameworks.api.schemas_de_resumen import (
    PendienteResponse,
    ResumenResponse,
)
from src.trabajos_practicos.frameworks.dependencies import get_resumen_controller, require_docente
from src.trabajos_practicos.frameworks.resumen_pdf import generar_resumen, nombre_de_archivo
from src.trabajos_practicos.interface_adapters.controllers.resumen_controller import (
    ResumenController,
)
from src.trabajos_practicos.interface_adapters.presenters.resumen_presenter import (
    PendienteSalida,
    ResumenSalida,
)
from src.trabajos_practicos.use_cases.pedidos import PedidoEnComision

router = APIRouter(tags=["trabajos_practicos"])


@router.get(
    "/trabajos-practicos/{trabajo_id}/comisiones/{comision_id}/resumen",
    response_model=ResumenResponse,
)
async def consultar_resumen(
    pedido: PedidoEnComision = Depends(pedido_en_comision),
    controller: ResumenController = Depends(get_resumen_controller),
) -> ResumenSalida:
    """Las notas de toda la comisión; las que todavía no se pueden ver no se mandan."""
    return await controller.consultar(pedido)


@router.get(
    "/trabajos-practicos/{trabajo_id}/comisiones/{comision_id}/resumen.pdf",
    response_class=Response,
    responses={status.HTTP_200_OK: {"content": {"application/pdf": {}}}},
)
async def descargar_resumen(
    pedido: PedidoEnComision = Depends(pedido_en_comision),
    controller: ResumenController = Depends(get_resumen_controller),
) -> Response:
    """Lo mismo que el resumen, en A4. El nombre del archivo viaja en `Content-Disposition`."""
    resumen = await controller.consultar(pedido)
    return Response(
        content=await generar_resumen(resumen),
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{nombre_de_archivo(resumen)}"'},
    )


@router.get(
    "/trabajos-practicos/comisiones/{comision_id}/pendientes",
    response_model=list[PendienteResponse],
)
async def consultar_pendientes(
    comision_id: UUID,
    usuario: JWTPayload = Depends(require_docente),
    controller: ResumenController = Depends(get_resumen_controller),
) -> list[PendienteSalida]:
    """Qué queda sin cerrar, para avisar antes de cerrar la comisión. Vacío si no falta nada."""
    return await controller.pendientes(usuario.usuario_id, comision_id)
