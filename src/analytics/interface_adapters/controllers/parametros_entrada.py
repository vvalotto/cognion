"""Parámetros del cálculo tal como llegan en un request (`US-MF-04c`)."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from src.analytics.entities.calculo.parametros import ParametrosDeCalculo


@dataclass(frozen=True)
class ParametrosEntrada:
    """Parámetros pedidos, todavía sin validar."""

    peso_evaluaciones: float
    no_realizada_cuenta_cero: bool

    def al_dominio(self) -> ParametrosDeCalculo:
        """Los valida al construir el valor del dominio."""
        return ParametrosDeCalculo(
            Decimal(str(self.peso_evaluaciones)), self.no_realizada_cuenta_cero
        )
