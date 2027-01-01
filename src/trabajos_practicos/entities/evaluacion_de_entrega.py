"""Agregado `EvaluacionDeEntrega`: lo que evaluó cada docente de un grupo en ella (`RF-30`)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from uuid import UUID

from src.trabajos_practicos.entities.errors import CriteriosSinMarcar
from src.trabajos_practicos.entities.grupo import Firma


class Valor(StrEnum):
    """Con qué se califica un criterio."""

    INSUFICIENTE = "insuficiente"
    ALCANZADO = "alcanzado"
    SUPERADO = "superado"


class HechoDeEvaluacion(StrEnum):
    """Qué cambió en una evaluación."""

    EVALUACION_CONFIRMADA = "evaluacion_confirmada"
    CRITERIO_CORREGIDO = "criterio_corregido"
    OBSERVACION_CORREGIDA = "observacion_corregida"


@dataclass(frozen=True)
class RenglonDeEvaluacion:
    """Un renglón del historial; `criterio_id` solo cuando se corrige un criterio."""

    hecho: HechoDeEvaluacion
    firma: Firma
    anterior: str = ""
    nuevo: str = ""
    criterio_id: UUID | None = None


@dataclass
class EvaluacionDeDocente:
    """Lo que marcó un docente; `confirmada` dice si ya la dio por terminada."""

    valores: dict[UUID, Valor] = field(default_factory=dict)
    observacion: str = ""
    confirmada: bool = False


@dataclass
class EvaluacionDeEntrega:
    """La evaluación de un grupo en una entrega, con la parte de cada docente.

    Cada uno modifica solo la suya: la de quien firma (INV-TP-09). Repetir un cambio no hace nada.
    `renglones` tiene lo que todavía no se guardó en el historial, que empieza al confirmar.
    """

    grupo_id: UUID
    entrega_id: UUID
    por_docente: dict[UUID, EvaluacionDeDocente] = field(default_factory=dict)
    renglones: list[RenglonDeEvaluacion] = field(default_factory=list, compare=False)

    def de(self, docente_id: UUID) -> EvaluacionDeDocente:
        """Lo que evaluó ese docente; vacío si no empezó."""
        return self.por_docente.get(docente_id, EvaluacionDeDocente())

    def confirmaron(self) -> set[UUID]:
        """Los docentes que confirmaron, sigan asignados o no."""
        return {docente for docente, suya in self.por_docente.items() if suya.confirmada}

    def marcar(self, criterio_id: UUID, valor: Valor, firma: Firma) -> None:
        """Pone o cambia el valor de un criterio."""
        mia = self.por_docente.setdefault(firma.docente_id, EvaluacionDeDocente())
        anterior = mia.valores.get(criterio_id)
        if anterior == valor:
            return
        mia.valores[criterio_id] = valor
        if mia.confirmada:
            self.renglones.append(
                RenglonDeEvaluacion(
                    HechoDeEvaluacion.CRITERIO_CORREGIDO, firma, anterior or "", valor, criterio_id
                )
            )

    def anotar(self, observacion: str, firma: Firma) -> None:
        """Reemplaza la observación."""
        mia = self.por_docente.setdefault(firma.docente_id, EvaluacionDeDocente())
        anterior, mia.observacion = mia.observacion, observacion.strip()
        if mia.confirmada and anterior != mia.observacion:
            self.renglones.append(
                RenglonDeEvaluacion(
                    HechoDeEvaluacion.OBSERVACION_CORREGIDA, firma, anterior, mia.observacion
                )
            )

    def confirmar(self, criterios: Sequence[UUID], firma: Firma) -> None:
        """Da por terminada la evaluación; levanta si falta marcar alguno (INV-TP-08)."""
        mia = self.por_docente.setdefault(firma.docente_id, EvaluacionDeDocente())
        faltan = [criterio for criterio in criterios if criterio not in mia.valores]
        if faltan:
            raise CriteriosSinMarcar(faltan)
        if not mia.confirmada:
            mia.confirmada = True
            self.renglones.append(
                RenglonDeEvaluacion(HechoDeEvaluacion.EVALUACION_CONFIRMADA, firma)
            )
