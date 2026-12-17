"""Salidas de la inscripción por autoservicio (`US-13.2.2`)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.identidad.use_cases.listar_comisiones_para_estudiante import (
    ComisionesParaEstudiante,
    ComisionParaEstudiante,
    CursadaAnteriorParaEstudiante,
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
class CursadaAnteriorSalida:
    """Una cursada anterior tal como la ve el estudiante (`US-13.2.3`)."""

    id: UUID
    materia_id: UUID
    materia: str
    horario: str
    docentes: list[str]
    motivo: str
    fecha: datetime | None


@dataclass(frozen=True)
class ComisionesParaEstudianteSalida:
    """Lo que cursa, lo que se le ofrece y lo que cursó."""

    cursando: list[ComisionParaEstudianteSalida]
    abiertas: list[ComisionParaEstudianteSalida]
    anteriores: list[CursadaAnteriorSalida]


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


def _presentar_anterior(vista: CursadaAnteriorParaEstudiante) -> CursadaAnteriorSalida:
    return CursadaAnteriorSalida(
        id=vista.id,
        materia_id=vista.materia_id,
        materia=vista.materia,
        horario=vista.horario,
        docentes=list(vista.docentes),
        motivo=vista.motivo,
        fecha=vista.fecha,
    )


def presentar_comisiones(listado: ComisionesParaEstudiante) -> ComisionesParaEstudianteSalida:
    """Arma la salida del listado."""
    return ComisionesParaEstudianteSalida(
        cursando=[_presentar(v) for v in listado.cursando],
        abiertas=[_presentar(v) for v in listado.abiertas],
        anteriores=[_presentar_anterior(v) for v in listado.anteriores],
    )
