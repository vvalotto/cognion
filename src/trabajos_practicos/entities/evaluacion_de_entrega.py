"""Agregado `EvaluacionDeEntrega`: lo que evaluó cada docente de un grupo en ella (`RF-30`)."""

from __future__ import annotations

from collections.abc import Collection, Sequence
from dataclasses import dataclass, field, replace
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from src.trabajos_practicos.entities.errors import (
    CriteriosSinMarcar,
    EntregaCerrada,
    EntregaNoCerrada,
)
from src.trabajos_practicos.entities.grupo import Firma
from src.trabajos_practicos.entities.historial_de_evaluacion import (
    HechoDeEvaluacion,
    RenglonDeEvaluacion,
)


class Valor(StrEnum):
    """Con qué se califica un criterio."""

    INSUFICIENTE = "insuficiente"
    ALCANZADO = "alcanzado"
    SUPERADO = "superado"


class EstadoDeEntrega(StrEnum):
    """En qué está la entrega de un grupo."""

    EN_CURSO = "en_curso"
    CERRADA = "cerrada"
    REABIERTA = "reabierta"


@dataclass
class EvaluacionDeDocente:
    """Lo que marcó un docente; `confirmada` dice si ya la dio por terminada."""

    valores: dict[UUID, Valor] = field(default_factory=dict)
    observacion: str = ""
    confirmada: bool = False


@dataclass(frozen=True)
class Cierre:
    """Cuándo se cerró por primera vez, para quiénes vale la nota y qué docentes contaron.

    Al volver a cerrar cambian solo los docentes (INV-TP-12).
    """

    en: datetime
    integrantes: frozenset[UUID]
    docentes: frozenset[UUID]


@dataclass
class EvaluacionDeEntrega:
    """La evaluación de un grupo en una entrega, con la parte de cada docente.

    Cada uno modifica solo la suya: la de quien firma (INV-TP-09), mientras no esté cerrada
    (INV-TP-11). Repetir un cambio no hace nada. `cierre` se conserva al reabrir. `renglones` tiene
    lo que todavía no se guardó en el historial, que empieza al confirmar.
    """

    grupo_id: UUID
    entrega_id: UUID
    por_docente: dict[UUID, EvaluacionDeDocente] = field(default_factory=dict)
    estado: EstadoDeEntrega = EstadoDeEntrega.EN_CURSO
    cierre: Cierre | None = None
    renglones: list[RenglonDeEvaluacion] = field(default_factory=list, compare=False)

    def de(self, docente_id: UUID) -> EvaluacionDeDocente:
        """Lo que evaluó ese docente; vacío si no empezó."""
        return self.por_docente.get(docente_id, EvaluacionDeDocente())

    def confirmaron(self) -> set[UUID]:
        """Los docentes que confirmaron, sigan asignados o no."""
        return _confirmaron(self.por_docente)

    def exigir_sin_cerrar(self) -> None:
        """Levanta `EntregaCerrada` si hay que reabrirla para cambiar algo (INV-TP-11)."""
        _exigir_sin_cerrar(self.estado)

    def marcar(self, criterio_id: UUID, valor: Valor, firma: Firma) -> None:
        """Pone o cambia el valor de un criterio."""
        _exigir_sin_cerrar(self.estado)
        mia = _parte_de(self.por_docente, firma)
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
        _exigir_sin_cerrar(self.estado)
        mia = _parte_de(self.por_docente, firma)
        anterior, mia.observacion = mia.observacion, observacion.strip()
        if mia.confirmada and anterior != mia.observacion:
            self.renglones.append(
                RenglonDeEvaluacion(
                    HechoDeEvaluacion.OBSERVACION_CORREGIDA, firma, anterior, mia.observacion
                )
            )

    def confirmar(self, criterios: Sequence[UUID], firma: Firma) -> None:
        """Da por terminada la evaluación; levanta si falta marcar alguno (INV-TP-08)."""
        _exigir_sin_cerrar(self.estado)
        mia = _parte_de(self.por_docente, firma)
        faltan = [criterio for criterio in criterios if criterio not in mia.valores]
        if faltan:
            raise CriteriosSinMarcar(faltan)
        if not mia.confirmada:
            mia.confirmada = True
            self.renglones.append(
                RenglonDeEvaluacion(HechoDeEvaluacion.EVALUACION_CONFIRMADA, firma)
            )

    def cerrar(self, cierre: Cierre, firma: Firma) -> None:
        """Da por buena la nota; un nuevo cierre conserva la fecha y los integrantes del primero."""
        _exigir_sin_cerrar(self.estado)
        anterior = self.cierre or cierre
        self.cierre = replace(anterior, docentes=cierre.docentes)
        self.estado = EstadoDeEntrega.CERRADA
        self.renglones.append(RenglonDeEvaluacion(HechoDeEvaluacion.ENTREGA_CERRADA, firma))

    def reabrir(self, firma: Firma) -> None:
        """Permite volver a corregir."""
        if self.estado is not EstadoDeEntrega.CERRADA:
            raise EntregaNoCerrada()
        self.estado = EstadoDeEntrega.REABIERTA
        self.renglones.append(RenglonDeEvaluacion(HechoDeEvaluacion.ENTREGA_REABIERTA, firma))

    def cuentan(self, evaluadores: Collection[UUID]) -> set[UUID]:
        """Los docentes que hacen la nota: los que confirmaron de esos evaluadores.

        Cerrada, son los que contaron al cerrar, aunque el reparto haya cambiado (INV-TP-18).
        """
        if self.estado is EstadoDeEntrega.CERRADA and self.cierre is not None:
            return set(self.cierre.docentes)
        return _confirmaron(self.por_docente) & set(evaluadores)


def _confirmaron(por_docente: dict[UUID, EvaluacionDeDocente]) -> set[UUID]:
    """Los docentes que dieron por terminada su parte."""
    return {docente for docente, suya in por_docente.items() if suya.confirmada}


def _exigir_sin_cerrar(estado: EstadoDeEntrega) -> None:
    """Levanta `EntregaCerrada` si hay que reabrirla para cambiar algo (INV-TP-11)."""
    if estado is EstadoDeEntrega.CERRADA:
        raise EntregaCerrada()


def _parte_de(por_docente: dict[UUID, EvaluacionDeDocente], firma: Firma) -> EvaluacionDeDocente:
    """La parte de quien firma; la agrega si no había empezado."""
    return por_docente.setdefault(firma.docente_id, EvaluacionDeDocente())
