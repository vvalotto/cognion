"""Quiénes están hoy en una comisión, según Identidad."""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass
from uuid import UUID

from src.trabajos_practicos.entities.errors import EstudianteNoInscripto, SinEstudiantes


@dataclass(frozen=True)
class Participantes:
    """Los inscriptos y los docentes asignados, con su nombre y en orden alfabético."""

    estudiantes: dict[UUID, str]
    docentes: dict[UUID, str]

    def exigir_inscriptos(self, estudiantes: Collection[UUID]) -> None:
        """Hay al menos uno y todos tienen la inscripción activa."""
        if not estudiantes:
            raise SinEstudiantes()
        if not self.estudiantes.keys() >= set(estudiantes):
            raise EstudianteNoInscripto()

    def nombres_de(self, estudiantes: Collection[UUID]) -> list[str]:
        """Los nombres de esos estudiantes, en orden."""
        return [nombre for quien, nombre in self.estudiantes.items() if quien in estudiantes]
