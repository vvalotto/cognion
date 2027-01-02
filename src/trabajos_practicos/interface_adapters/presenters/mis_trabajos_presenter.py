"""Presenter de las notas del estudiante: lo que no le corresponde no sale del servidor.

Nunca lleva observaciones, autores de una nota, historial, el oral de un compañero ni nada de
otros grupos (`RNF-SEG-2`).
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID

from src.trabajos_practicos.entities.calculo_final import nota_del_oral
from src.trabajos_practicos.entities.evaluacion_de_entrega import EvaluacionDeEntrega
from src.trabajos_practicos.entities.notas import (
    nota_de_la_entrega,
    nota_del_criterio,
    redondear,
)
from src.trabajos_practicos.entities.notas_del_estudiante import (
    EstadoParaEstudiante,
    MiGrupo,
    NotasDelEstudiante,
)
from src.trabajos_practicos.entities.trabajo_practico import Entrega, Pesos
from src.trabajos_practicos.interface_adapters.presenters.final_presenter import (
    NotaFinalSalida,
    presentar_nota_final,
)
from src.trabajos_practicos.interface_adapters.presenters.grupos_presenter import nombrar_grupo
from src.trabajos_practicos.interface_adapters.presenters.notas_presenter import (
    NotaSalida,
    presentar_nota,
)
from src.trabajos_practicos.use_cases.detalle_de_trabajo import DetalleDeTrabajo


@dataclass(frozen=True)
class MiTrabajoEnListaSalida:
    """Un trabajo práctico que cursa."""

    id: UUID
    nombre: str
    materia_nombre: str
    horario: str


@dataclass(frozen=True)
class IntegranteSalida:
    """Alguien de su grupo."""

    nombre: str
    soy_yo: bool


@dataclass(frozen=True)
class MiGrupoSalida:
    """Su grupo de hoy."""

    nombre: str
    integrantes: list[IntegranteSalida]


@dataclass(frozen=True)
class MiCriterioSalida:
    """Un criterio de la rúbrica; con nota solo si la entrega está cerrada."""

    texto: str
    nota: NotaSalida | None


@dataclass(frozen=True)
class MiEntregaSalida:
    """Una entrega; con nota solo si está cerrada."""

    id: UUID
    nombre: str
    consigna: str
    estado: str
    nota: NotaSalida | None
    criterios: list[MiCriterioSalida]


@dataclass(frozen=True)
class MiNotaFinalSalida:
    """Su nota final; todo nulo mientras no esté cerrada."""

    estado: str
    nota: NotaFinalSalida | None
    ausente: bool
    oral: Decimal | None
    material: str | None


@dataclass(frozen=True)
class MiTrabajoSalida(MiTrabajoEnListaSalida):
    """Un trabajo práctico con sus notas; `promedio` es el de las entregas cerradas."""

    pesos: Pesos
    grupo: MiGrupoSalida | None
    entregas: list[MiEntregaSalida]
    promedio: NotaSalida | None
    entregas_con_nota: int
    entregas_que_cuentan: int
    final: MiNotaFinalSalida


def presentar_en_lista(detalle: DetalleDeTrabajo, comision_id: UUID) -> MiTrabajoEnListaSalida:
    """Arma un trabajo de la lista."""
    return MiTrabajoEnListaSalida(
        id=detalle.trabajo.id,
        nombre=detalle.trabajo.nombre,
        materia_nombre=detalle.materia_nombre,
        horario=detalle.comisiones[comision_id].horario,
    )


def presentar_mi_trabajo(notas: NotasDelEstudiante, detalle: DetalleDeTrabajo) -> MiTrabajoSalida:
    """Arma el trabajo con las notas de quien consulta."""
    mias, trabajo = notas.mis_entregas(), detalle.trabajo
    promedio = mias.promedio()
    return MiTrabajoSalida(
        **vars(presentar_en_lista(detalle, notas.cursado.comision_id)),
        pesos=trabajo.pesos,
        grupo=_presentar_grupo(notas.mi_grupo, notas.estudiante_id),
        entregas=[_presentar_entrega(notas, entrega) for entrega in trabajo.entregas],
        promedio=None if promedio is None else presentar_nota(promedio),
        entregas_con_nota=len(mias.notas),
        entregas_que_cuentan=len(notas.entregas.vigentes),
        final=_presentar_final(notas),
    )


def _presentar_grupo(mi_grupo: MiGrupo | None, yo: UUID) -> MiGrupoSalida | None:
    """Arma su grupo; nulo si no tiene."""
    if mi_grupo is None:
        return None
    return MiGrupoSalida(
        nombrar_grupo(mi_grupo.grupo),
        [IntegranteSalida(nombre, quien == yo) for quien, nombre in mi_grupo.integrantes.items()],
    )


def _presentar_entrega(notas: NotasDelEstudiante, entrega: Entrega) -> MiEntregaSalida:
    """Arma una entrega con su rúbrica."""
    estado, evaluacion = notas.entrega(entrega.id)
    return MiEntregaSalida(
        id=entrega.id,
        nombre=entrega.nombre,
        consigna=entrega.consigna,
        estado=estado,
        nota=None if evaluacion is None else _nota_de(evaluacion),
        criterios=[
            MiCriterioSalida(c.texto, None if evaluacion is None else _nota_de(evaluacion, c.id))
            for c in entrega.criterios
        ],
    )


def _nota_de(evaluacion: EvaluacionDeEntrega, criterio_id: UUID | None = None) -> NotaSalida | None:
    """La nota de una entrega cerrada, o la de uno de sus criterios."""
    docentes = frozenset[UUID]() if evaluacion.cierre is None else evaluacion.cierre.docentes
    if criterio_id is not None:
        return presentar_nota(nota_del_criterio(evaluacion, docentes, criterio_id))
    nota = nota_de_la_entrega(evaluacion, docentes)
    return None if nota is None else presentar_nota(nota)


def _presentar_final(notas: NotasDelEstudiante) -> MiNotaFinalSalida:
    """Arma la nota final; sin datos mientras no esté cerrada."""
    estado, mi_grupo = notas.estado_de_la_final(), notas.mi_grupo
    if mi_grupo is None or estado is not EstadoParaEstudiante.CERRADA:
        return MiNotaFinalSalida(estado, None, False, None, None)
    suya = mi_grupo.final.de(notas.estudiante_id)
    oral = None if suya.ausente else nota_del_oral(suya)
    return MiNotaFinalSalida(
        estado=estado,
        nota=presentar_nota_final(notas.resultado(mi_grupo)),
        ausente=suya.ausente,
        oral=None if oral is None else redondear(oral),
        material=None if suya.ausente else mi_grupo.final.material,
    )
