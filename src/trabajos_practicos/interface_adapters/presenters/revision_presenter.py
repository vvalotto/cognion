"""Presenter de la revisión: quien todavía no ve las notas recibe solo quiénes confirmaron."""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from src.trabajos_practicos.entities.evaluacion_abierta import EvaluacionAbierta
from src.trabajos_practicos.entities.historial_de_evaluacion import (
    RenglonDeEvaluacion,
)
from src.trabajos_practicos.entities.notas import nota_del_criterio, nota_del_docente
from src.trabajos_practicos.entities.revision import Revision
from src.trabajos_practicos.interface_adapters.presenters.evaluacion_presenter import (
    DocenteQueEvaluaSalida,
)
from src.trabajos_practicos.interface_adapters.presenters.grupos_presenter import (
    PersonaSalida,
    nombrar_grupo,
)
from src.trabajos_practicos.interface_adapters.presenters.notas_presenter import (
    NotaSalida,
    presentar_nota,
)


@dataclass(frozen=True)
class ValorDeDocenteSalida:
    """Con qué calificó un docente un criterio."""

    docente_id: UUID
    valor: str


@dataclass(frozen=True)
class CriterioRevisadoSalida:
    """Un criterio, su nota y lo que puso cada docente que cuenta."""

    id: UUID
    texto: str
    nota: NotaSalida
    valores: list[ValorDeDocenteSalida]


@dataclass(frozen=True)
class NotaDeDocenteSalida:
    """La nota de un docente que cuenta, con su observación."""

    docente_id: UUID
    nombre: str
    nota: NotaSalida
    observacion: str


@dataclass(frozen=True)
class CambioSalida:
    """Un renglón del historial; `criterio` es su texto, si se corrigió uno."""

    hecho: str
    docente: str
    en: datetime
    criterio: str | None
    anterior: str
    nuevo: str
    nota: Decimal | None


@dataclass(frozen=True)
class NotasDeEntregaSalida:
    """Lo que solo ve quien ya puede ver las notas."""

    nota: NotaSalida
    criterios: list[CriterioRevisadoSalida]
    docentes: list[NotaDeDocenteSalida]
    historial: list[CambioSalida]


@dataclass(frozen=True)
class RevisionSalida:
    """La entrega de un grupo; `notas` es nulo si quien consulta todavía no las puede ver."""

    grupo_id: UUID
    grupo_nombre: str
    integrantes: list[PersonaSalida]
    entrega_id: UUID
    entrega_nombre: str
    estado: str
    me_toca: bool
    docentes: list[DocenteQueEvaluaSalida]
    cerrada_por: str | None
    notas: NotasDeEntregaSalida | None


def presentar_revision(revision: Revision) -> RevisionSalida:
    """Arma la revisión según lo que puede ver quien consulta."""
    abierta, nombres = revision.abierta, revision.nombres
    cerrada_por = revision.cerrada_por()
    confirmaron = abierta.evaluacion.confirmaron()
    return RevisionSalida(
        grupo_id=abierta.grupo.id,
        grupo_nombre=nombrar_grupo(abierta.grupo),
        integrantes=_por_nombre(nombres, revision.nota.integrantes()),
        entrega_id=abierta.entrega.id,
        entrega_nombre=abierta.entrega.nombre,
        estado=abierta.evaluacion.estado,
        me_toca=abierta.yo in abierta.evaluadores(),
        docentes=[
            DocenteQueEvaluaSalida(docente.id, docente.nombre, docente.id in confirmaron)
            for docente in _por_nombre(nombres, abierta.evaluadores())
        ],
        cerrada_por=None if cerrada_por is None else nombres[cerrada_por],
        notas=_presentar_notas(revision) if revision.nota.la_veo() else None,
    )


def _presentar_notas(revision: Revision) -> NotasDeEntregaSalida | None:
    """Arma las notas con los docentes que cuentan; nulo si no confirmó ninguno."""
    abierta = revision.abierta
    nota = revision.nota.valor()
    if nota is None:
        return None
    docentes = _por_nombre(revision.nombres, revision.nota.cuentan())
    textos = {criterio.id: criterio.texto for criterio in abierta.entrega.criterios}
    return NotasDeEntregaSalida(
        nota=presentar_nota(nota),
        criterios=_presentar_criterios(abierta, docentes),
        docentes=[_presentar_docente(abierta, docente) for docente in docentes],
        historial=[_presentar_cambio(r, revision.nombres, textos) for r in revision.historial],
    )


def _presentar_criterios(
    abierta: EvaluacionAbierta, docentes: list[PersonaSalida]
) -> list[CriterioRevisadoSalida]:
    """Arma la rúbrica con lo que puso cada uno."""
    evaluacion, cuentan = abierta.evaluacion, [docente.id for docente in docentes]
    return [
        CriterioRevisadoSalida(
            id=criterio.id,
            texto=criterio.texto,
            nota=presentar_nota(nota_del_criterio(evaluacion, cuentan, criterio.id)),
            valores=[
                ValorDeDocenteSalida(docente.id, evaluacion.de(docente.id).valores[criterio.id])
                for docente in docentes
            ],
        )
        for criterio in abierta.entrega.criterios
    ]


def _presentar_docente(abierta: EvaluacionAbierta, docente: PersonaSalida) -> NotaDeDocenteSalida:
    """Arma la nota de un docente."""
    suya = abierta.evaluacion.de(docente.id)
    nota = presentar_nota(nota_del_docente(suya))
    return NotaDeDocenteSalida(docente.id, docente.nombre, nota, suya.observacion)


def _presentar_cambio(
    renglon: RenglonDeEvaluacion, nombres: dict[UUID, str], textos: dict[UUID, str]
) -> CambioSalida:
    """Arma un renglón del historial."""
    return CambioSalida(
        hecho=renglon.hecho,
        docente=nombres[renglon.firma.docente_id],
        en=renglon.firma.en,
        criterio=None if renglon.criterio_id is None else textos[renglon.criterio_id],
        anterior=renglon.anterior,
        nuevo=renglon.nuevo,
        nota=renglon.nota,
    )


def _por_nombre(nombres: dict[UUID, str], ids: Collection[UUID]) -> list[PersonaSalida]:
    """Las personas con esos ids, en orden alfabético."""
    return sorted((PersonaSalida(i, nombres[i]) for i in ids), key=lambda p: p.nombre.casefold())
