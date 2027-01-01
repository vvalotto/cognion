"""Lo que se mira para decidir si se cierra la nota final de un grupo (`RF-33`)."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from src.trabajos_practicos.entities.docente_de_final import DocenteDeFinal
from src.trabajos_practicos.entities.evaluacion_final import HechoFinal, RenglonFinal
from src.trabajos_practicos.entities.final_del_grupo import FinalDelGrupo

HECHOS_RESERVADOS = {HechoFinal.ORAL_PUESTO, HechoFinal.NOTA_GUARDADA}


@dataclass(frozen=True)
class RevisionFinal:
    """La evaluación final con su historial, del más viejo al más nuevo.

    `nombres` tiene a todos los que figuran, también a quienes ya no están en la comisión.
    """

    final: FinalDelGrupo
    historial: list[RenglonFinal]
    nombres: dict[UUID, str]

    def cuentas(self) -> set[UUID]:
        """Todos los que hay que nombrar."""
        cuentas = {renglon.firma.docente_id for renglon in self.historial}
        cuentas |= {r.estudiante_id for r in self.historial if r.estudiante_id is not None}
        for suya in self.final.evaluacion.por_estudiante.values():
            cuentas |= suya.orales.keys()
        return cuentas | self.final.docentes()

    def cerrada_por(self) -> UUID | None:
        """Quién la cerró la última vez."""
        for renglon in reversed(self.historial):
            if renglon.hecho is HechoFinal.FINAL_CERRADA:
                return renglon.firma.docente_id
        return None

    def visible(self) -> list[RenglonFinal]:
        """El historial, sin los orales ajenos ni las notas que todavía no puede ver."""
        docente = DocenteDeFinal(self.final)
        return [renglon for renglon in self.historial if _lo_ve(docente, renglon)]


def _lo_ve(docente: DocenteDeFinal, renglon: RenglonFinal) -> bool:
    """Lo que no lleva una nota, lo propio y lo de un estudiante cuya nota ya ve."""
    if renglon.hecho not in HECHOS_RESERVADOS or renglon.estudiante_id is None:
        return True
    if docente.ve_los_orales_de(renglon.estudiante_id):
        return True
    return renglon.firma.docente_id == docente.id and renglon.hecho is HechoFinal.ORAL_PUESTO
