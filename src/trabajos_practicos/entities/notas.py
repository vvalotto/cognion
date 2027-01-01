"""Cálculo de las notas de una entrega, con fracciones: no se pierde nada al promediar (`RF-31`)."""

from __future__ import annotations

from collections.abc import Collection, Iterable
from decimal import Decimal
from fractions import Fraction
from math import floor
from uuid import UUID

from src.trabajos_practicos.entities.evaluacion_de_entrega import (
    EstadoDeEntrega,
    EvaluacionDeDocente,
    EvaluacionDeEntrega,
    Valor,
)
from src.trabajos_practicos.entities.grupo import Grupo

PUNTOS = {Valor.INSUFICIENTE: 4, Valor.ALCANZADO: 7, Valor.SUPERADO: 10}
DESDE_ALCANZADO = Fraction(11, 2)
DESDE_SUPERADO = Fraction(17, 2)
CENTESIMO = Decimal("0.01")


def nota_del_docente(evaluacion: EvaluacionDeDocente) -> Fraction:
    """El promedio de sus criterios."""
    return promedio(Fraction(PUNTOS[valor]) for valor in evaluacion.valores.values())


def nota_de_la_entrega(
    evaluacion: EvaluacionDeEntrega, docentes: Collection[UUID]
) -> Fraction | None:
    """El promedio de las notas de esos docentes; `None` si no hay ninguno."""
    if not docentes:
        return None
    return promedio(nota_del_docente(evaluacion.de(docente)) for docente in docentes)


def nota_cerrada(evaluacion: EvaluacionDeEntrega) -> Fraction | None:
    """La nota de una entrega cerrada, con los docentes que contaron; `None` si no lo está."""
    if evaluacion.estado is not EstadoDeEntrega.CERRADA or evaluacion.cierre is None:
        return None
    return nota_de_la_entrega(evaluacion, evaluacion.cierre.docentes)


def nota_del_criterio(
    evaluacion: EvaluacionDeEntrega, docentes: Collection[UUID], criterio_id: UUID
) -> Fraction:
    """El promedio de lo que pusieron esos docentes en un criterio."""
    valores = (evaluacion.de(docente).valores[criterio_id] for docente in docentes)
    return promedio(Fraction(PUNTOS[valor]) for valor in valores)


def nivel_de(nota: Fraction) -> Valor:
    """El nivel de una nota sin redondear."""
    if nota < DESDE_ALCANZADO:
        return Valor.INSUFICIENTE
    return Valor.ALCANZADO if nota < DESDE_SUPERADO else Valor.SUPERADO


def redondear(nota: Fraction) -> Decimal:
    """La nota con dos decimales, como se muestra; una mitad exacta sube."""
    centesimos = floor(nota * 100 + Fraction(1, 2))
    return (Decimal(centesimos) / 100).quantize(CENTESIMO)


def a_entero(nota: Fraction) -> int:
    """La nota final redondeada; una mitad exacta sube."""
    return floor(nota + Fraction(1, 2))


def evaluacion_que_cuenta(
    evaluaciones: Iterable[EvaluacionDeEntrega], estudiante_id: UUID
) -> EvaluacionDeEntrega | None:
    """La que le vale a un estudiante entre las de sus grupos en una entrega (INV-TP-12).

    Es la primera que se cerró con él en el grupo, aunque ahora esté reabierta.
    """
    cerradas = [
        (evaluacion.cierre.en, evaluacion)
        for evaluacion in evaluaciones
        if evaluacion.cierre is not None and estudiante_id in evaluacion.cierre.integrantes
    ]
    return min(cerradas, key=lambda par: par[0])[1] if cerradas else None


def grupos_a_los_que_cuenta(
    grupo_id: UUID, evaluaciones: Collection[EvaluacionDeEntrega], grupos: Iterable[Grupo]
) -> set[UUID]:
    """Los grupos con algún estudiante al que le vale la nota de `grupo_id` en esa entrega."""
    return {
        grupo.id
        for grupo in grupos
        for estudiante_id in grupo.integrantes
        if (cuenta := evaluacion_que_cuenta(evaluaciones, estudiante_id)) is not None
        and cuenta.grupo_id == grupo_id
    }


def promedio(numeros: Iterable[Fraction]) -> Fraction:
    """El promedio exacto; tiene que haber al menos un número."""
    todos = list(numeros)
    return sum(todos, Fraction(0)) / len(todos)
