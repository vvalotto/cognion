"""Presenter de la evaluación propia: de los demás docentes solo dice si confirmaron (`RF-30`)."""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass
from uuid import UUID

from src.trabajos_practicos.entities.evaluacion_abierta import EvaluacionAbierta
from src.trabajos_practicos.entities.grupo import Grupo
from src.trabajos_practicos.entities.participantes import Participantes
from src.trabajos_practicos.interface_adapters.presenters.grupos_presenter import (
    PersonaSalida,
    elegir_personas,
    nombrar_grupo,
)


@dataclass(frozen=True)
class DocenteQueEvaluaSalida:
    """Un docente al que le toca el grupo, y si ya confirmó."""

    id: UUID
    nombre: str
    confirmo: bool


@dataclass(frozen=True)
class CriterioMarcadoSalida:
    """Un criterio y con qué lo calificó quien consulta; `None` si no lo marcó."""

    id: UUID
    texto: str
    valor: str | None


@dataclass(frozen=True)
class EvaluacionSalida:
    """La evaluación de quien consulta."""

    grupo_id: UUID
    grupo_nombre: str
    integrantes: list[PersonaSalida]
    entrega_id: UUID
    entrega_nombre: str
    criterios: list[CriterioMarcadoSalida]
    observacion: str
    confirmada: bool
    otros_docentes: list[DocenteQueEvaluaSalida]


def presentar_evaluacion(abierta: EvaluacionAbierta) -> EvaluacionSalida:
    """Arma la evaluación propia, sin los valores ni las observaciones ajenas."""
    personas, mia = abierta.grupos.participantes, abierta.mia
    return EvaluacionSalida(
        grupo_id=abierta.grupo.id,
        grupo_nombre=nombrar_grupo(abierta.grupo),
        integrantes=presentar_integrantes(abierta.grupo, personas),
        entrega_id=abierta.entrega.id,
        entrega_nombre=abierta.entrega.nombre,
        criterios=[
            CriterioMarcadoSalida(c.id, c.texto, mia.valores.get(c.id))
            for c in abierta.entrega.criterios
        ],
        observacion=mia.observacion,
        confirmada=mia.confirmada,
        otros_docentes=presentar_evaluadores(
            abierta.otros_evaluadores(), abierta.evaluacion.confirmaron(), personas
        ),
    )


def presentar_integrantes(grupo: Grupo, personas: Participantes) -> list[PersonaSalida]:
    """Los integrantes que siguen en la comisión."""
    return elegir_personas(personas.estudiantes, grupo.integrantes)


def presentar_evaluadores(
    evaluadores: Collection[UUID], confirmaron: Collection[UUID], personas: Participantes
) -> list[DocenteQueEvaluaSalida]:
    """Los docentes a los que les toca el grupo, con quiénes confirmaron."""
    return [
        DocenteQueEvaluaSalida(docente.id, docente.nombre, docente.id in confirmaron)
        for docente in elegir_personas(personas.docentes, evaluadores)
    ]
