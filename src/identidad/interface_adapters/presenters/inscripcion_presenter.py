"""Salidas de la inscripción por autoservicio (`US-13.2.2`)."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from src.identidad.use_cases.listar_comisiones_para_estudiante import (
    ComisionesParaEstudiante,
    ComisionParaEstudiante,
)


@dataclass(frozen=True)
class ComisionParaEstudianteSalida:
    """Una comisión tal como la ve el estudiante."""

    id: UUID
    materia_id: UUID
    materia: str
    horario: str
    docentes: list[str]
    ya_cursa_la_materia: bool


@dataclass(frozen=True)
class ComisionesParaEstudianteSalida:
    """Lo que cursa y lo que se le ofrece."""

    cursando: list[ComisionParaEstudianteSalida]
    abiertas: list[ComisionParaEstudianteSalida]


@dataclass(frozen=True)
class InscripcionSalida:
    """Comisión en la que el estudiante quedó anotado."""

    comision_id: UUID


def _presentar(vista: ComisionParaEstudiante) -> ComisionParaEstudianteSalida:
    return ComisionParaEstudianteSalida(
        id=vista.id,
        materia_id=vista.materia_id,
        materia=vista.materia,
        horario=vista.horario,
        docentes=list(vista.docentes),
        ya_cursa_la_materia=vista.ya_cursa_la_materia,
    )


def presentar_comisiones(listado: ComisionesParaEstudiante) -> ComisionesParaEstudianteSalida:
    """Arma la salida del listado."""
    return ComisionesParaEstudianteSalida(
        cursando=[_presentar(v) for v in listado.cursando],
        abiertas=[_presentar(v) for v in listado.abiertas],
    )
