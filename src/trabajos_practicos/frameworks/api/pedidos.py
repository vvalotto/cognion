"""Dependencias FastAPI que arman el pedido del docente desde la ruta, el cuerpo y su sesión."""

from __future__ import annotations

from dataclasses import replace
from uuid import UUID

from fastapi import Depends

from src.shared.entities.jwt import JWTPayload
from src.trabajos_practicos.frameworks.api.schemas import (
    CambioDeGrupoRequest,
    ComisionDestinoRequest,
    DocentesRequest,
    EntregaRequest,
    EstudiantesRequest,
)
from src.trabajos_practicos.frameworks.api.schemas_de_evaluacion import (
    MarcarCriterioRequest,
    ObservacionRequest,
)
from src.trabajos_practicos.frameworks.api.schemas_de_revision import CerrarEntregaRequest
from src.trabajos_practicos.frameworks.dependencies import require_docente
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoDeArmar,
    PedidoDeCambioDeGrupo,
    PedidoDeCierre,
    PedidoDeDocentes,
    PedidoDeEntrega,
    PedidoDeEvaluacion,
    PedidoDeMarca,
    PedidoDeObservacion,
    PedidoDeSumar,
    PedidoEnComision,
    PedidoSobreGrupo,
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


def pedido_sobre_grupo(
    grupo_id: UUID, usuario: JWTPayload = Depends(require_docente)
) -> PedidoSobreGrupo:
    """El docente autenticado, sobre el grupo de la ruta."""
    return PedidoSobreGrupo(usuario.usuario_id, grupo_id)


def pedido_de_armar(
    body: EstudiantesRequest, pedido: PedidoEnComision = Depends(pedido_en_comision)
) -> PedidoDeArmar:
    """Armar un grupo con los estudiantes que vienen en el cuerpo."""
    return PedidoDeArmar(
        pedido.docente_id, pedido.trabajo_id, pedido.comision_id, body.estudiantes_ids
    )


def pedido_de_sumar(
    body: EstudiantesRequest, pedido: PedidoSobreGrupo = Depends(pedido_sobre_grupo)
) -> PedidoDeSumar:
    """Sumar al grupo los estudiantes que vienen en el cuerpo."""
    return PedidoDeSumar(pedido.docente_id, pedido.grupo_id, body.estudiantes_ids)


def pedido_de_cambio_de_grupo(
    body: CambioDeGrupoRequest, pedido: PedidoSobreGrupo = Depends(pedido_sobre_grupo)
) -> PedidoDeCambioDeGrupo:
    """Pasar a un integrante al grupo que viene en el cuerpo."""
    return PedidoDeCambioDeGrupo(
        pedido.docente_id, pedido.grupo_id, body.estudiante_id, body.grupo_destino_id
    )


def pedido_de_docentes(
    body: DocentesRequest, pedido: PedidoSobreGrupo = Depends(pedido_sobre_grupo)
) -> PedidoDeDocentes:
    """Asignar al grupo los docentes que vienen en el cuerpo."""
    return PedidoDeDocentes(pedido.docente_id, pedido.grupo_id, body.docentes_ids)


def pedido_de_docentes_en_entrega(
    entrega_id: UUID, pedido: PedidoDeDocentes = Depends(pedido_de_docentes)
) -> PedidoDeDocentes:
    """Como `pedido_de_docentes`, solo para la entrega de la ruta."""
    return replace(pedido, entrega_id=entrega_id)


def pedido_de_evaluacion(
    entrega_id: UUID, pedido: PedidoSobreGrupo = Depends(pedido_sobre_grupo)
) -> PedidoDeEvaluacion:
    """La evaluación del docente autenticado, del grupo y la entrega de la ruta."""
    return PedidoDeEvaluacion(pedido.docente_id, pedido.grupo_id, entrega_id)


def pedido_de_marca(
    criterio_id: UUID,
    body: MarcarCriterioRequest,
    pedido: PedidoDeEvaluacion = Depends(pedido_de_evaluacion),
) -> PedidoDeMarca:
    """Marcar el criterio de la ruta con el valor que viene en el cuerpo."""
    return PedidoDeMarca(
        pedido.docente_id, pedido.grupo_id, pedido.entrega_id, criterio_id, body.valor
    )


def pedido_de_observacion(
    body: ObservacionRequest, pedido: PedidoDeEvaluacion = Depends(pedido_de_evaluacion)
) -> PedidoDeObservacion:
    """Guardar la observación que viene en el cuerpo."""
    return PedidoDeObservacion(pedido.docente_id, pedido.grupo_id, pedido.entrega_id, body.texto)


def pedido_de_cierre(
    body: CerrarEntregaRequest, pedido: PedidoDeEvaluacion = Depends(pedido_de_evaluacion)
) -> PedidoDeCierre:
    """Cerrar con la nota que viene en el cuerpo."""
    return PedidoDeCierre(pedido.docente_id, pedido.grupo_id, pedido.entrega_id, body.nota)
