"""Dependencias FastAPI que arman el pedido del docente desde la ruta, el cuerpo y su sesión."""

from __future__ import annotations

from uuid import UUID

from fastapi import Depends

from src.shared.entities.jwt import JWTPayload
from src.trabajos_practicos.frameworks.api.schemas import ComisionDestinoRequest, EntregaRequest
from src.trabajos_practicos.frameworks.dependencies import require_docente
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoDeEntrega,
    PedidoEnComision,
    PedidoSobreTrabajo,
)


def pedido_sobre_trabajo(
    trabajo_id: UUID, usuario: JWTPayload = Depends(require_docente)
) -> PedidoSobreTrabajo:
    """El docente autenticado, sobre el trabajo de la ruta."""
    return PedidoSobreTrabajo(usuario.usuario_id, trabajo_id)


def pedido_de_entrega(
    body: EntregaRequest, pedido: PedidoSobreTrabajo = Depends(pedido_sobre_trabajo)
) -> PedidoDeEntrega:
    """El contenido de una entrega que viene en el cuerpo."""
    return PedidoDeEntrega(
        pedido.docente_id, pedido.trabajo_id, body.nombre, body.consigna, body.criterios
    )


def pedido_para_destino(
    body: ComisionDestinoRequest, pedido: PedidoSobreTrabajo = Depends(pedido_sobre_trabajo)
) -> PedidoEnComision:
    """Llevar el trabajo a la comisión que viene en el cuerpo."""
    return PedidoEnComision(pedido.docente_id, pedido.trabajo_id, body.comision_id)


def pedido_en_comision(
    comision_id: UUID, pedido: PedidoSobreTrabajo = Depends(pedido_sobre_trabajo)
) -> PedidoEnComision:
    """Actuar sobre el trabajo en la comisión que viene en la ruta."""
    return PedidoEnComision(pedido.docente_id, pedido.trabajo_id, comision_id)
