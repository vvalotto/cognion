"""Presenter de las notas: con dos decimales y su nivel (`RF-31`)."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction

from src.trabajos_practicos.entities.notas import nivel_de, redondear


@dataclass(frozen=True)
class NotaSalida:
    """Una nota redondeada y el nivel de la nota sin redondear."""

    valor: Decimal
    nivel: str


def presentar_nota(nota: Fraction) -> NotaSalida:
    """Arma una nota."""
    return NotaSalida(redondear(nota), nivel_de(nota))
