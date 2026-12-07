"""Calculadores de componente: evaluaciones y sesiones en vivo (`ADR-038`).

Funciones puras. Cada una devuelve un valor de 0 a 10 por estudiante, o `None` cuando el componente
no existe para la comisión (no hubo actividades o no hubo sesiones).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID

from src.analytics.entities.calculo.parametros import ParametrosDeCalculo

ESCALA = Decimal(10)


@dataclass(frozen=True)
class EvaluacionRealizada:
    """Una evaluación finalizada: cuántas preguntas acertó de las que tenía."""

    actividad_id: UUID
    cantidad_correctas: int
    cantidad_total: int


def calcular_evaluaciones(
    estudiantes: Sequence[UUID],
    actividades: Sequence[UUID],
    realizadas: Mapping[UUID, Sequence[EvaluacionRealizada]],
    parametros: ParametrosDeCalculo,
) -> dict[UUID, Decimal | None]:
    """Promedio de `10 × correctas / total` sobre las actividades de período abierto.

    Una actividad no realizada cuenta 0, o se omite si `no_realizada_cuenta_cero` es falso. Sin
    actividades el componente no existe y todos reciben `None`.
    """
    if not actividades:
        return {estudiante: None for estudiante in estudiantes}
    no_realizada = Decimal(0) if parametros.no_realizada_cuenta_cero else None
    return {
        estudiante: _promedio(actividades, realizadas.get(estudiante, ()), no_realizada)
        for estudiante in estudiantes
    }


def _promedio(
    actividades: Sequence[UUID],
    realizadas: Sequence[EvaluacionRealizada],
    no_realizada: Decimal | None,
) -> Decimal | None:
    """Promedio de un estudiante; `None` si no quedó ninguna actividad para promediar."""
    por_actividad = {r.actividad_id: _nota(r) for r in realizadas if r.actividad_id in actividades}
    notas = [por_actividad.get(actividad, no_realizada) for actividad in actividades]
    consideradas = [nota for nota in notas if nota is not None]
    if not consideradas:
        return None
    return sum(consideradas, Decimal(0)) / len(consideradas)


def _nota(evaluacion: EvaluacionRealizada) -> Decimal:
    """`10 × correctas / total`; una evaluación sin preguntas vale 0."""
    if evaluacion.cantidad_total == 0:
        return Decimal(0)
    return ESCALA * evaluacion.cantidad_correctas / evaluacion.cantidad_total


def calcular_en_vivo(
    estudiantes: Sequence[UUID],
    puntos_por_sesion: Sequence[Mapping[UUID, int]],
) -> dict[UUID, Decimal | None]:
    """Puntos acumulados de todas las sesiones, relativos al máximo del grupo.

    El que más suma recibe 10 y los demás `10 × puntos / máximo`. Quien faltó a una sesión suma 0
    en ella. Sin sesiones el componente no existe (`None`); con sesiones y máximo 0, todos 0.
    """
    if not puntos_por_sesion:
        return {estudiante: None for estudiante in estudiantes}
    acumulado = {
        estudiante: sum(sesion.get(estudiante, 0) for sesion in puntos_por_sesion)
        for estudiante in estudiantes
    }
    maximo = max(acumulado.values(), default=0)
    if maximo <= 0:
        return {estudiante: Decimal(0) for estudiante in estudiantes}
    return {estudiante: ESCALA * puntos / maximo for estudiante, puntos in acumulado.items()}
