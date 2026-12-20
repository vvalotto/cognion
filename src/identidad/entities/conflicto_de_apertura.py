"""Estudiante que impide que una comisión vuelva a estar abierta (`US-13.3.3`)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EstudianteEnOtraComision:
    """Nombre del estudiante y horario de la otra comisión abierta en la que cursa la materia."""

    nombre: str
    horario: str
