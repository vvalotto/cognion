"""Las inscripciones de un Estudiante, vistas desde Actividad Evaluativa (`US-13.1.2`).

Reúne en un solo lugar qué puede ver y rendir un estudiante que tiene varias comisiones. Los
datos son de Identidad; acá se consultan.
"""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class InscripcionEnComision:
    """Una inscripción: en qué comisión, si está activa y si la comisión está abierta."""

    comision_id: UUID
    activa: bool
    abierta: bool


def _activas_en(
    inscripciones: tuple[InscripcionEnComision, ...], comisiones: Collection[UUID]
) -> list[InscripcionEnComision]:
    return [i for i in inscripciones if i.activa and i.comision_id in comisiones]


@dataclass(frozen=True)
class InscripcionesDelEstudiante:
    """Todas las inscripciones de un Estudiante, activas y de baja."""

    inscripciones: tuple[InscripcionEnComision, ...] = ()

    def puede_ver(self, comisiones: Collection[UUID]) -> bool:
        """Si alguna de sus inscripciones activas es en una de esas comisiones."""
        return bool(_activas_en(self.inscripciones, comisiones))

    def puede_rendir(self, comisiones: Collection[UUID]) -> bool:
        """Si alguna de sus inscripciones activas en esas comisiones es en una abierta."""
        return any(i.abierta for i in _activas_en(self.inscripciones, comisiones))

    def puede_abrir(self, comisiones: Collection[UUID], *, empezada: bool) -> bool:
        """Si puede entrar a una actividad de esas comisiones, nueva o ya empezada.

        Lo que empezó se termina aunque después haya dejado la materia: para eso alcanza con
        haber estado inscripto en alguna de esas comisiones.
        """
        if empezada and any(i.comision_id in comisiones for i in self.inscripciones):
            return True
        return self.puede_ver(comisiones)

    def comisiones_activas(self) -> list[UUID]:
        """Comisiones en las que tiene inscripción activa, abiertas o cerradas."""
        return [i.comision_id for i in self.inscripciones if i.activa]

    def comisiones_en_las_que_estuvo(self) -> frozenset[UUID]:
        """Comisiones en las que tiene o tuvo inscripción."""
        return frozenset(i.comision_id for i in self.inscripciones)

    def comision_de(self, comisiones: Collection[UUID]) -> UUID | None:
        """La comisión, entre esas, que lo representa: activa antes que de baja, abierta primero."""
        candidatas = [i for i in self.inscripciones if i.comision_id in comisiones]
        if not candidatas:
            return None
        return max(candidatas, key=lambda i: (i.activa, i.abierta)).comision_id
