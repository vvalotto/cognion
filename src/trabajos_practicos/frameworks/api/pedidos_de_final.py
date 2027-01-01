"""Dependencias FastAPI que arman los pedidos sobre la nota final de un grupo."""

from __future__ import annotations

from uuid import UUID

from fastapi import Depends

from src.trabajos_practicos.frameworks.api.pedidos import pedido_sobre_grupo
from src.trabajos_practicos.frameworks.api.schemas_de_final import (
    CerrarFinalRequest,
    MaterialRequest,
    OralRequest,
)
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoDeAusencia,
    PedidoDeCierreFinal,
    PedidoDeMaterial,
    PedidoDeOral,
    PedidoSobreGrupo,
)


def pedido_de_material(
    body: MaterialRequest, pedido: PedidoSobreGrupo = Depends(pedido_sobre_grupo)
) -> PedidoDeMaterial:
    """Calificar el material con el valor que viene en el cuerpo."""
    return PedidoDeMaterial(pedido.docente_id, pedido.grupo_id, body.valor)


def pedido_de_oral(
    estudiante_id: UUID, body: OralRequest, pedido: PedidoSobreGrupo = Depends(pedido_sobre_grupo)
) -> PedidoDeOral:
    """Ponerle al estudiante de la ruta la nota que viene en el cuerpo."""
    return PedidoDeOral(pedido.docente_id, pedido.grupo_id, estudiante_id, body.nota)


def pedido_de_ausencia(
    estudiante_id: UUID, pedido: PedidoSobreGrupo = Depends(pedido_sobre_grupo)
) -> PedidoDeAusencia:
    """Marcar que el estudiante de la ruta faltó al oral."""
    return PedidoDeAusencia(pedido.docente_id, pedido.grupo_id, estudiante_id, True)


def pedido_de_presencia(
    estudiante_id: UUID, pedido: PedidoSobreGrupo = Depends(pedido_sobre_grupo)
) -> PedidoDeAusencia:
    """Quitar la ausencia del estudiante de la ruta."""
    return PedidoDeAusencia(pedido.docente_id, pedido.grupo_id, estudiante_id, False)


def pedido_de_cierre_final(
    body: CerrarFinalRequest, pedido: PedidoSobreGrupo = Depends(pedido_sobre_grupo)
) -> PedidoDeCierreFinal:
    """Cerrar con las notas que vienen en el cuerpo."""
    return PedidoDeCierreFinal(pedido.docente_id, pedido.grupo_id, dict(body.notas))
