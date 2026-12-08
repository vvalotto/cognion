"""Parámetros del cálculo del resultado final: datos, no código (`ADR-038`)."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TypedDict

from src.analytics.entities.errors import ParametrosDeCalculoInvalidos


class DatosDeParametros(TypedDict):
    """Forma serializada de los parámetros, tal como se guarda con la foto."""

    peso_evaluaciones: str
    no_realizada_cuenta_cero: bool


@dataclass(frozen=True)
class ParametrosDeCalculo:
    """Lo que el docente puede ajustar del cálculo; los valores por defecto son los de `ponderada-v1`.

    `peso_evaluaciones` es `p` en `p × evaluaciones + (1 − p) × en vivo`, entre 0 y 1.
    `no_realizada_cuenta_cero` dice si una actividad no realizada pesa 0 en el promedio de
    evaluaciones (verdadero) o se deja afuera (falso).
    """

    peso_evaluaciones: Decimal = Decimal("0.5")
    no_realizada_cuenta_cero: bool = True

    def __post_init__(self) -> None:
        """Rechaza un peso fuera de `[0, 1]` o con más de dos decimales."""
        if not Decimal(0) <= self.peso_evaluaciones <= Decimal(1):
            raise ParametrosDeCalculoInvalidos(
                "El peso de las evaluaciones tiene que estar entre 0 y 1."
            )
        if self.peso_evaluaciones != self.peso_evaluaciones.quantize(Decimal("0.01")):
            raise ParametrosDeCalculoInvalidos(
                "El peso de las evaluaciones admite hasta dos decimales."
            )

    def como_datos(self) -> DatosDeParametros:
        """Forma serializable para guardar con la foto."""
        return {
            "peso_evaluaciones": str(self.peso_evaluaciones),
            "no_realizada_cuenta_cero": self.no_realizada_cuenta_cero,
        }

    @classmethod
    def desde_datos(cls, datos: DatosDeParametros) -> ParametrosDeCalculo:
        """Reconstruye los parámetros guardados con una foto."""
        return cls(
            peso_evaluaciones=Decimal(str(datos["peso_evaluaciones"])),
            no_realizada_cuenta_cero=bool(datos["no_realizada_cuenta_cero"]),
        )
