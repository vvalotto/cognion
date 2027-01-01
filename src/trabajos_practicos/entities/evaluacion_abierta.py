"""La evaluación de un grupo, abierta por un docente, con las reglas de la rúbrica y el reparto."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from src.trabajos_practicos.entities.errors import NoEvaluaAlGrupo, RubricaCambiada
from src.trabajos_practicos.entities.evaluacion_de_entrega import (
    EvaluacionDeDocente,
    EvaluacionDeEntrega,
    Valor,
)
from src.trabajos_practicos.entities.grupo import Grupo
from src.trabajos_practicos.entities.grupos_de_la_comision import GruposDeLaComision
from src.trabajos_practicos.entities.trabajo_practico import Entrega


@dataclass
class EvaluacionAbierta:
    """Una evaluación con su grupo, su entrega y los demás grupos de la comisión.

    Quien la abrió es quien firma en `grupos`.
    """

    grupos: GruposDeLaComision
    grupo: Grupo
    entrega: Entrega
    evaluacion: EvaluacionDeEntrega

    @property
    def yo(self) -> UUID:
        """El docente que la abrió."""
        return self.grupos.firma.docente_id

    @property
    def mia(self) -> EvaluacionDeDocente:
        """Lo que evaluó quien la abrió."""
        return self.evaluacion.de(self.yo)

    def evaluadores(self) -> set[UUID]:
        """Los docentes a los que les toca el grupo en esta entrega."""
        return self.grupos.evaluadores(self.grupo, self.entrega.id)

    def otros_evaluadores(self) -> set[UUID]:
        """Los evaluadores, sin quien la abrió."""
        return self.evaluadores() - {self.yo}

    def exigir_que_me_toque(self) -> None:
        """Levanta `NoEvaluaAlGrupo` si quien la abrió no lo tiene asignado."""
        if self.yo not in self.evaluadores():
            raise NoEvaluaAlGrupo()

    def exigir_que_pueda_modificar(self) -> None:
        """Le toca, y la entrega no está anulada en la comisión."""
        self.exigir_que_me_toque()
        self.grupos.trabajo.exigir_vigente(self.entrega.id, self.grupos.comision_id)

    def marcar(self, criterio_id: UUID, valor: Valor) -> None:
        """Marca un criterio de la rúbrica vigente."""
        if criterio_id not in self._criterios():
            raise RubricaCambiada()
        self.evaluacion.marcar(criterio_id, valor, self.grupos.firma)

    def anotar(self, observacion: str) -> None:
        """Reemplaza la observación de quien la abrió."""
        self.evaluacion.anotar(observacion, self.grupos.firma)

    def confirmar(self) -> None:
        """Confirma la de quien la abrió y deja fija la rúbrica para todos (INV-TP-03)."""
        self.evaluacion.confirmar(self._criterios(), self.grupos.firma)
        self.entrega.rubrica_fija = True

    def integrantes(self) -> set[UUID]:
        """Los estudiantes del grupo que hoy están en la comisión."""
        return self.grupo.integrantes & self.grupos.participantes.estudiantes.keys()

    def _criterios(self) -> list[UUID]:
        """Los criterios de la rúbrica, en orden."""
        return [criterio.id for criterio in self.entrega.criterios]
