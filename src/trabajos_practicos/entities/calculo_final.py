"""Cálculo de la nota final de un estudiante, con fracciones (`RF-33`, `RNF-EXAC-1`)."""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction

from src.trabajos_practicos.entities.entregas_de_la_comision import EntregasDelEstudiante
from src.trabajos_practicos.entities.evaluacion_de_entrega import Valor
from src.trabajos_practicos.entities.evaluacion_final import FinalDeEstudiante
from src.trabajos_practicos.entities.notas import PUNTOS, a_entero, nivel_de, promedio
from src.trabajos_practicos.entities.trabajo_practico import Pesos

NOTA_DE_AUSENTE = PUNTOS[Valor.INSUFICIENTE]


@dataclass(frozen=True)
class Calculo:
    """Cuánto aporta cada parte, ya multiplicada por su peso y sin redondear."""

    entregas: Fraction
    oral: Fraction
    material: Fraction

    @property
    def total(self) -> Fraction:
        """La nota sin redondear."""
        return self.entregas + self.oral + self.material


@dataclass(frozen=True)
class ResultadoFinal:
    """La nota final de un estudiante o, si está pendiente, qué le falta.

    Un ausente al oral tiene nota y no tiene `calculo`.
    """

    nota: int | None = None
    nivel: Valor | None = None
    calculo: Calculo | None = None
    faltan: list[str] = field(default_factory=list)


def calcular_final(
    pesos: Pesos, entregas: EntregasDelEstudiante, suya: FinalDeEstudiante, material: Valor | None
) -> ResultadoFinal:
    """La nota; el nivel se decide antes de redondear (INV-TP-13 e INV-TP-14)."""
    if suya.ausente:
        return ResultadoFinal(NOTA_DE_AUSENTE, Valor.INSUFICIENTE)
    promedio_de_entregas, oral = entregas.promedio(), nota_del_oral(suya)
    faltan = _que_falta(entregas, oral, material)
    if faltan or promedio_de_entregas is None or oral is None or material is None:
        return ResultadoFinal(faltan=faltan)
    calculo = Calculo(
        promedio_de_entregas * Fraction(pesos.entregas, 100),
        oral * Fraction(pesos.oral, 100),
        PUNTOS[material] * Fraction(pesos.material, 100),
    )
    return ResultadoFinal(a_entero(calculo.total), nivel_de(calculo.total), calculo)


def _que_falta(
    entregas: EntregasDelEstudiante, oral: Fraction | None, material: Valor | None
) -> list[str]:
    """Lo que hay que completar para tener la nota, para mostrarlo."""
    faltan = [f"cerrar «{nombre}»" for nombre in entregas.faltan]
    if not faltan and not entregas.notas:
        faltan.append("una entrega")
    if oral is None:
        faltan.append("el oral")
    if material is None:
        faltan.append("el material")
    return faltan


def nota_del_oral(suya: FinalDeEstudiante) -> Fraction | None:
    """El promedio de las notas que le pusieron; `None` si no hay ninguna."""
    if not suya.orales:
        return None
    return promedio(Fraction(nota) for nota in suya.orales.values())
