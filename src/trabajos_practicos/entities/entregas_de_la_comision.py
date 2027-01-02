"""Las entregas evaluadas de una comisión: qué nota le cuenta a cada estudiante (`RF-33`)."""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from uuid import UUID

from src.trabajos_practicos.entities.evaluacion_de_entrega import EvaluacionDeEntrega
from src.trabajos_practicos.entities.notas import evaluacion_que_cuenta, nota_cerrada, promedio
from src.trabajos_practicos.entities.trabajo_practico import Entrega


@dataclass(frozen=True)
class EntregasDelEstudiante:
    """Las notas que le cuentan a un estudiante, y los nombres de las que falta cerrar."""

    notas: list[Fraction]
    faltan: list[str]

    def promedio(self) -> Fraction | None:
        """El promedio de las que tiene; `None` si no tiene ninguna."""
        return promedio(self.notas) if self.notas else None


@dataclass(frozen=True)
class EntregasDeLaComision:
    """Las entregas que cuentan en la comisión y lo evaluado en ellas, de todos sus grupos."""

    vigentes: list[Entrega]
    evaluaciones: list[EvaluacionDeEntrega]

    def de_un_grupo(self, entrega_id: UUID, grupo_id: UUID) -> EvaluacionDeEntrega:
        """La de un grupo en una entrega; vacía si nadie empezó."""
        for evaluacion in self.evaluaciones:
            if (evaluacion.entrega_id, evaluacion.grupo_id) == (entrega_id, grupo_id):
                return evaluacion
        return EvaluacionDeEntrega(grupo_id, entrega_id)

    def que_cuenta(self, entrega_id: UUID, estudiante_id: UUID) -> EvaluacionDeEntrega | None:
        """La que le vale a un estudiante, aunque sea de un grupo anterior (INV-TP-12)."""
        suyas = (e for e in self.evaluaciones if e.entrega_id == entrega_id)
        return evaluacion_que_cuenta(suyas, estudiante_id)

    def del_estudiante(self, estudiante_id: UUID, grupo_id: UUID) -> EntregasDelEstudiante:
        """Sus notas; no se espera una que su grupo cerró antes de que él llegara."""
        la_cerro_su_grupo = {
            e.entrega_id
            for e in self.evaluaciones
            if e.grupo_id == grupo_id and nota_cerrada(e) is not None
        }
        notas, faltan = [], []
        for entrega in self.vigentes:
            cuenta = self.que_cuenta(entrega.id, estudiante_id)
            nota = None if cuenta is None else nota_cerrada(cuenta)
            if nota is not None:
                notas.append(nota)
            elif cuenta is not None or entrega.id not in la_cerro_su_grupo:
                faltan.append(entrega.nombre)
        return EntregasDelEstudiante(notas, faltan)
