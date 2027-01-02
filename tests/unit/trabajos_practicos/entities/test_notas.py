"""El cálculo de las notas y qué evaluación le cuenta a cada estudiante (`RF-31`)."""

from datetime import timedelta
from decimal import Decimal
from fractions import Fraction
from uuid import uuid4

import pytest

from src.trabajos_practicos.entities.evaluacion_de_entrega import (
    Cierre,
    EvaluacionDeDocente,
    EvaluacionDeEntrega,
    Valor,
)
from src.trabajos_practicos.entities.grupo import Firma
from src.trabajos_practicos.entities.notas import (
    evaluacion_que_cuenta,
    nivel_de,
    nota_de_la_entrega,
    nota_del_criterio,
    nota_del_docente,
    redondear,
)
from tests.unit.trabajos_practicos._fakes import AHORA

pytestmark = pytest.mark.historia("US-14.2.2")

I, A, S = Valor.INSUFICIENTE, Valor.ALCANZADO, Valor.SUPERADO
K1, K2 = uuid4(), uuid4()
YO, OTRA, ANA = uuid4(), uuid4(), uuid4()


def con(*valores):
    return EvaluacionDeDocente({uuid4(): valor for valor in valores}, confirmada=True)


@pytest.mark.parametrize(
    ("valores", "nota"),
    [([I], 4), ([A], 7), ([S], 10), ([A, S], Fraction(17, 2)), ([I, I, S], 6), ([I, A, A], 6)],
)
def test_la_nota_de_un_docente_es_el_promedio_de_sus_criterios(valores, nota):
    assert nota_del_docente(con(*valores)) == nota


def test_la_nota_de_la_entrega_promedia_a_los_docentes_que_cuentan():
    evaluacion = EvaluacionDeEntrega(
        uuid4(),
        uuid4(),
        {YO: EvaluacionDeDocente({K1: A, K2: A}), OTRA: EvaluacionDeDocente({K1: A, K2: S})},
    )

    assert nota_de_la_entrega(evaluacion, {YO, OTRA}) == Fraction(31, 4)
    assert nota_de_la_entrega(evaluacion, {OTRA}) == Fraction(17, 2)
    assert nota_de_la_entrega(evaluacion, set()) is None
    assert nota_del_criterio(evaluacion, {YO, OTRA}, K2) == Fraction(17, 2)


def test_el_promedio_es_de_docentes_y_no_de_todos_los_valores_juntos():
    """Tres tercios exactos: con punto flotante no daría justo."""
    evaluacion = EvaluacionDeEntrega(uuid4(), uuid4(), {YO: con(I, I, A), OTRA: con(A, A, I)})

    assert nota_de_la_entrega(evaluacion, {YO, OTRA}) == Fraction(11, 2)
    assert nivel_de(Fraction(11, 2)) is A


@pytest.mark.parametrize(
    ("nota", "nivel"),
    [
        (Fraction(4), I),
        (Fraction(54999, 10000), I),
        (Fraction(11, 2), A),
        (Fraction(84999, 10000), A),
        (Fraction(17, 2), S),
        (Fraction(10), S),
    ],
)
def test_el_nivel_sale_de_la_nota_sin_redondear(nota, nivel):
    assert nivel_de(nota) is nivel


@pytest.mark.parametrize(
    ("nota", "vista"),
    [
        (Fraction(57, 8), "7.13"),
        (Fraction(20, 3), "6.67"),
        (Fraction(16, 3), "5.33"),
        (Fraction(7), "7.00"),
        (Fraction(1099, 200), "5.50"),
    ],
)
def test_dos_decimales_y_la_mitad_sube(nota, vista):
    assert str(redondear(nota)) == vista
    assert redondear(nota) == Decimal(vista)


class TestLaQueCuenta:
    def cerrada(self, minutos, *integrantes):
        una = EvaluacionDeEntrega(uuid4(), uuid4())
        en = AHORA + timedelta(minutes=minutos)
        una.cerrar(Cierre(en, frozenset(integrantes), frozenset({YO})), Firma(YO, en))
        return una

    def test_la_primera_que_se_cerro_con_el_estudiante(self):
        despues, antes, ajena = self.cerrada(20, ANA), self.cerrada(10, ANA), self.cerrada(0)

        assert evaluacion_que_cuenta([despues, ajena, antes], ANA) is antes

    def test_sigue_contando_aunque_la_reabran_y_la_cierren_mas_tarde(self):
        primera, segunda = self.cerrada(10, ANA), self.cerrada(20, ANA)
        tarde = AHORA + timedelta(hours=1)
        primera.reabrir(Firma(YO, tarde))
        assert evaluacion_que_cuenta([primera, segunda], ANA) is primera

        primera.cerrar(Cierre(tarde, frozenset(), frozenset({OTRA})), Firma(YO, tarde))

        assert evaluacion_que_cuenta([primera, segunda], ANA) is primera
        assert primera.cierre == Cierre(
            AHORA + timedelta(minutes=10), frozenset({ANA}), frozenset({OTRA})
        )

    def test_sin_ninguna_cerrada_no_hay(self):
        assert evaluacion_que_cuenta([EvaluacionDeEntrega(uuid4(), uuid4())], ANA) is None
