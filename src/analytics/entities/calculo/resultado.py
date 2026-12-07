"""Arma las filas del resultado final a partir de lo leído (`ADR-038`). Función pura."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from uuid import UUID

from src.analytics.entities.calculo.componentes import (
    EvaluacionRealizada,
    calcular_en_vivo,
    calcular_evaluaciones,
)
from src.analytics.entities.calculo.parametros import ParametrosDeCalculo
from src.analytics.entities.calculo.politica import (
    Componentes,
    PoliticaDeCalculo,
    redondear,
)
from src.analytics.entities.resultado_de_cierre import FilaDeResultado


@dataclass(frozen=True)
class DatosDeCierre:
    """Todo lo leído de la comisión que el cálculo necesita."""

    estudiantes: Sequence[tuple[UUID, str]]
    actividades: Sequence[UUID]
    realizadas: Mapping[UUID, Sequence[EvaluacionRealizada]]
    puntos_por_sesion: Sequence[Mapping[UUID, int]]


def calcular_filas(
    datos: DatosDeCierre, politica: PoliticaDeCalculo, parametros: ParametrosDeCalculo
) -> tuple[FilaDeResultado, ...]:
    """Una fila por estudiante, ordenada alfabéticamente por nombre."""
    ids = [estudiante_id for estudiante_id, _ in datos.estudiantes]
    evaluaciones = calcular_evaluaciones(ids, datos.actividades, datos.realizadas, parametros)
    en_vivo = calcular_en_vivo(ids, datos.puntos_por_sesion)
    filas = [
        FilaDeResultado(
            estudiante_id=estudiante_id,
            nombre=nombre,
            evaluaciones=redondear(evaluaciones[estudiante_id]),
            en_vivo=redondear(en_vivo[estudiante_id]),
            final=politica.combinar(
                Componentes(evaluaciones[estudiante_id], en_vivo[estudiante_id]), parametros
            ),
        )
        for estudiante_id, nombre in datos.estudiantes
    ]
    return tuple(sorted(filas, key=lambda fila: fila.nombre.casefold()))
