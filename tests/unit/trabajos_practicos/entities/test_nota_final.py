"""El cálculo de la nota final y qué entregas le cuentan a cada estudiante (`RF-32`, `RF-33`)."""

from datetime import timedelta
from decimal import Decimal
from fractions import Fraction
from uuid import uuid4

import pytest

from src.trabajos_practicos.entities.calculo_final import calcular_final
from src.trabajos_practicos.entities.entregas_de_la_comision import (
    EntregasDeLaComision,
    EntregasDelEstudiante,
)
from src.trabajos_practicos.entities.errors import NotaFinalNoCerrada, NotaOralInvalida
from src.trabajos_practicos.entities.evaluacion_de_entrega import (
    Cierre,
    EstadoDeEntrega,
    EvaluacionDeDocente,
    EvaluacionDeEntrega,
    Valor,
)
from src.trabajos_practicos.entities.evaluacion_final import (
    EvaluacionFinal,
    FinalDeEstudiante,
    HechoFinal,
)
from src.trabajos_practicos.entities.grupo import Firma
from src.trabajos_practicos.entities.notas import redondear
from src.trabajos_practicos.entities.trabajo_practico import Entrega, Pesos
from tests.unit.trabajos_practicos._fakes import AHORA

pytestmark = pytest.mark.historia("US-14.3.1")

I, A, S = Valor.INSUFICIENTE, Valor.ALCANZADO, Valor.SUPERADO
YO, OTRA, ANA, BRUNO = (uuid4() for _ in range(4))
VIEJO, NUEVO = uuid4(), uuid4()
MIA = Firma(YO, AHORA)


def oral(*notas):
    return FinalDeEstudiante({uuid4(): nota for nota in notas})


def final(entregas, oral_, material, pesos=None):
    notas = EntregasDelEstudiante([Fraction(nota) for nota in entregas], [])
    return calcular_final(pesos or Pesos(), notas, oral_, material)


def test_suma_cada_parte_con_su_peso_y_redondea_al_final():
    resultado = final(["7.5"], oral(8), S)

    assert redondear(resultado.calculo.total) == Decimal("7.85")
    assert (resultado.nota, resultado.nivel) == (8, A)
    partes = resultado.calculo
    assert (partes.entregas, partes.oral, partes.material) == (Fraction(21, 4), Fraction(8, 5), 1)


@pytest.mark.parametrize(
    ("total", "nota", "nivel"),
    [
        ("8.5", 9, S),
        ("8.49", 8, A),
        ("8.499999", 8, A),
        ("5.5", 6, A),
        ("5.49", 5, I),
        ("10", 10, S),
    ],
)
def test_el_nivel_se_decide_antes_de_redondear_y_una_mitad_sube(total, nota, nivel):
    resultado = final([total], oral(1), I, Pesos(100, 0, 0))

    assert (resultado.nota, resultado.nivel) == (nota, nivel)


def test_el_oral_y_las_entregas_se_promedian():
    resultado = final([7, 8, 8], oral(8, 9), A)

    assert resultado.calculo.entregas == Fraction(23, 3) * Fraction(7, 10)
    assert resultado.calculo.oral == Fraction(17, 2) * Fraction(1, 5)


def test_con_algo_pendiente_no_hay_nota_y_dice_que_falta():
    notas = EntregasDelEstudiante([Fraction(7)], ["Diseño", "Cierre"])

    resultado = calcular_final(Pesos(), notas, FinalDeEstudiante(), None)

    assert (resultado.nota, resultado.nivel, resultado.calculo) == (None, None, None)
    assert resultado.faltan == ["cerrar «Diseño»", "cerrar «Cierre»", "el oral", "el material"]
    assert final([], oral(8), S).faltan == ["una entrega"]


def test_un_ausente_tiene_4_aunque_le_falte_todo_o_tenga_un_oral():
    nada = EntregasDelEstudiante([], ["Diseño"])
    for suya in (FinalDeEstudiante(ausente=True), FinalDeEstudiante({YO: 10}, ausente=True)):
        resultado = calcular_final(Pesos(), nada, suya, None)
        assert (resultado.nota, resultado.nivel, resultado.faltan) == (4, I, [])


class TestEntregasDelEstudiante:
    """Dos entregas; Ana pasó del grupo viejo al nuevo."""

    def setup_method(self):
        self.uno, self.dos = Entrega(uuid4(), "Uno"), Entrega(uuid4(), "Dos")

    def cerrada(self, grupo, entrega, valor, *integrantes, minutos=0):
        cierre = Cierre(AHORA + timedelta(minutes=minutos), frozenset(integrantes), frozenset({YO}))
        return EvaluacionDeEntrega(
            grupo,
            entrega.id,
            {YO: EvaluacionDeDocente({uuid4(): valor}, confirmada=True)},
            EstadoDeEntrega.CERRADA,
            cierre,
        )

    def de_ana(self, *evaluaciones, vigentes=None):
        comision = EntregasDeLaComision(vigentes or [self.uno, self.dos], list(evaluaciones))
        return comision.del_estudiante(ANA, NUEVO)

    def test_cuenta_la_primera_que_se_cerro_con_ella(self):
        suyas = self.de_ana(
            self.cerrada(NUEVO, self.uno, I, ANA, BRUNO, minutos=5),
            self.cerrada(VIEJO, self.uno, S, ANA),
            self.cerrada(NUEVO, self.dos, A, ANA, BRUNO),
        )

        assert (suyas.notas, suyas.faltan, suyas.promedio()) == ([10, 7], [], Fraction(17, 2))

    def test_falta_la_que_su_grupo_no_cerro_y_no_la_que_cerro_sin_ella(self):
        suyas = self.de_ana(self.cerrada(NUEVO, self.uno, S, BRUNO))

        assert (suyas.notas, suyas.faltan, suyas.promedio()) == ([], ["Dos"], None)

    def test_una_reabierta_deja_pendiente_a_quien_le_cuenta(self):
        reabierta = self.cerrada(VIEJO, self.uno, S, ANA)
        reabierta.estado = EstadoDeEntrega.REABIERTA
        cerrada_sin_ella = self.cerrada(NUEVO, self.uno, A, BRUNO)

        assert "Uno" in self.de_ana(reabierta, cerrada_sin_ella).faltan

    def test_una_anulada_no_cuenta_ni_se_espera(self):
        suyas = self.de_ana(
            self.cerrada(NUEVO, self.uno, A, ANA),
            self.cerrada(NUEVO, self.dos, S, ANA),
            vigentes=[self.uno],
        )

        assert (suyas.notas, suyas.faltan) == ([7], [])


class TestEvaluacionFinal:
    """Qué guarda y qué anota."""

    def setup_method(self):
        self.final = EvaluacionFinal(uuid4())

    def hechos(self):
        return [(r.hecho, r.estudiante_id, r.anterior, r.nuevo) for r in self.final.renglones]

    def test_anota_los_cambios_con_el_valor_anterior_y_no_las_repeticiones(self):
        for valor in (A, A, S):
            self.final.evaluar_material(valor, MIA)
        for nota in (8, 8, 9):
            self.final.poner_oral(ANA, nota, MIA)
        for ausente in (False, True, True, False):
            self.final.marcar_ausencia(ANA, ausente, MIA)

        assert self.hechos() == [
            (HechoFinal.MATERIAL_EVALUADO, None, "", "alcanzado"),
            (HechoFinal.MATERIAL_EVALUADO, None, "alcanzado", "superado"),
            (HechoFinal.ORAL_PUESTO, ANA, "", "8"),
            (HechoFinal.ORAL_PUESTO, ANA, "8", "9"),
            (HechoFinal.AUSENCIA_MARCADA, ANA, "", ""),
            (HechoFinal.AUSENCIA_QUITADA, ANA, "", ""),
        ]
        assert self.final.de(ANA).orales == {YO: 9}

    @pytest.mark.parametrize("nota", [0, 11, -1])
    def test_el_oral_va_de_1_a_10(self, nota):
        with pytest.raises(NotaOralInvalida):
            self.final.poner_oral(ANA, nota, MIA)

    def test_cada_docente_tiene_su_nota(self):
        self.final.poner_oral(ANA, 8, MIA)
        self.final.poner_oral(ANA, 6, Firma(OTRA, AHORA))

        assert self.final.de(ANA).orales == {YO: 8, OTRA: 6}

    def test_al_volver_a_cerrar_anota_solo_las_notas_que_cambiaron(self):
        self.final.cerrar({ANA: 8, BRUNO: 4}, MIA)
        self.final.reabrir(MIA)
        self.final.renglones.clear()

        self.final.cerrar({ANA: 9, BRUNO: 4}, MIA)

        assert self.hechos() == [
            (HechoFinal.NOTA_GUARDADA, ANA, "8", "9"),
            (HechoFinal.FINAL_CERRADA, None, "", ""),
        ]
        assert self.final.cerrada

    def test_solo_se_reabre_lo_cerrado(self):
        with pytest.raises(NotaFinalNoCerrada):
            self.final.reabrir(MIA)

    def test_quien_cambia_de_grupo_trae_lo_suyo(self):
        origen = EvaluacionFinal(uuid4(), por_estudiante={ANA: FinalDeEstudiante({OTRA: 7}, True)})

        self.final.recibir(ANA, origen, MIA)
        self.final.recibir(BRUNO, origen, MIA)

        assert self.final.por_estudiante == {ANA: FinalDeEstudiante({OTRA: 7}, True)}
        assert origen.por_estudiante == {}
        assert [h[0] for h in self.hechos()] == [HechoFinal.ESTUDIANTE_RECIBIDO]
