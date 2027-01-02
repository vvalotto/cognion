"""Lo que se mira para decidir si se cierra la entrega de un grupo (`RF-31`)."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from src.trabajos_practicos.entities.evaluacion_abierta import EvaluacionAbierta
from src.trabajos_practicos.entities.historial_de_evaluacion import (
    HechoDeEvaluacion,
    RenglonDeEvaluacion,
)
from src.trabajos_practicos.entities.nota_del_grupo import NotaDelGrupo


@dataclass(frozen=True)
class Revision:
    """Una evaluación con su historial, del más viejo al más nuevo.

    `nombres` tiene a todos los que figuran, también a quienes ya no están en la comisión.
    """

    abierta: EvaluacionAbierta
    historial: list[RenglonDeEvaluacion]
    nombres: dict[UUID, str]

    @property
    def nota(self) -> NotaDelGrupo:
        """La nota que resulta."""
        return NotaDelGrupo(self.abierta)

    def cuentas(self) -> set[UUID]:
        """Todos los que hay que nombrar."""
        autores = {renglon.firma.docente_id for renglon in self.historial}
        return autores | self.nota.integrantes() | self.abierta.evaluadores() | self.nota.cuentan()

    def cerrada_por(self) -> UUID | None:
        """Quién la cerró la última vez."""
        for renglon in reversed(self.historial):
            if renglon.hecho is HechoDeEvaluacion.ENTREGA_CERRADA:
                return renglon.firma.docente_id
        return None
