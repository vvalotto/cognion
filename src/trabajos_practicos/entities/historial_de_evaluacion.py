"""El historial de una evaluación: de solo agregar, desde que alguien confirma (`RNF-TRAZ-1`)."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from enum import StrEnum
from uuid import UUID

from src.trabajos_practicos.entities.grupo import Firma


class HechoDeEvaluacion(StrEnum):
    """Qué cambió en una evaluación."""

    EVALUACION_CONFIRMADA = "evaluacion_confirmada"
    CRITERIO_CORREGIDO = "criterio_corregido"
    OBSERVACION_CORREGIDA = "observacion_corregida"
    ENTREGA_CERRADA = "entrega_cerrada"
    ENTREGA_REABIERTA = "entrega_reabierta"


@dataclass(frozen=True)
class RenglonDeEvaluacion:
    """Un renglón del historial; `criterio_id` solo cuando se corrige un criterio.

    `nota` es la que quedó después del cambio.
    """

    hecho: HechoDeEvaluacion
    firma: Firma
    anterior: str = ""
    nuevo: str = ""
    criterio_id: UUID | None = None
    nota: Decimal | None = None
