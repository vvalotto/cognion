"""Política de combinación y registro de políticas versionadas (`ADR-038`).

Una política es inmutable: cambiar una regla es agregar una versión nueva al registro, porque hay
fotos guardadas que citan la anterior.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Protocol

from src.analytics.entities.calculo.parametros import ParametrosDeCalculo
from src.analytics.entities.errors import PoliticaDeCalculoDesconocida

POLITICA_VIGENTE = "ponderada-v1"
_UN_DECIMAL = Decimal("0.1")


@dataclass(frozen=True)
class Componentes:
    """Los dos componentes de un estudiante, sin redondear (`None` = el componente no existe)."""

    evaluaciones: Decimal | None
    en_vivo: Decimal | None


class PoliticaDeCalculo(Protocol):
    """Combina los dos componentes en el resultado final de un estudiante."""

    identificador: str

    def combinar(self, componentes: Componentes, parametros: ParametrosDeCalculo) -> Decimal | None:
        """Resultado final con una decimal, o `None` si no hay ningún componente."""
        ...


class PoliticaPonderadaV1:
    """`p × evaluaciones + (1 − p) × en vivo`; si falta un componente, el otro pesa el 100 %."""

    identificador = "ponderada-v1"

    def combinar(self, componentes: Componentes, parametros: ParametrosDeCalculo) -> Decimal | None:
        """Combina sin redondear los componentes y redondea una sola vez al final."""
        evaluaciones, en_vivo = componentes.evaluaciones, componentes.en_vivo
        if evaluaciones is None and en_vivo is None:
            return None
        if en_vivo is None:
            return redondear(evaluaciones)
        if evaluaciones is None:
            return redondear(en_vivo)
        peso = parametros.peso_evaluaciones
        return redondear(peso * evaluaciones + (Decimal(1) - peso) * en_vivo)


def redondear(valor: Decimal | None) -> Decimal | None:
    """Una decimal, mitad hacia arriba."""
    if valor is None:
        return None
    return valor.quantize(_UN_DECIMAL, rounding=ROUND_HALF_UP)


REGISTRO_DE_POLITICAS: dict[str, PoliticaDeCalculo] = {
    PoliticaPonderadaV1.identificador: PoliticaPonderadaV1(),
}


def politica_por_id(politica_id: str) -> PoliticaDeCalculo:
    """Busca una política en el registro único; un id desconocido es un error."""
    try:
        return REGISTRO_DE_POLITICAS[politica_id]
    except KeyError:
        raise PoliticaDeCalculoDesconocida(politica_id) from None
