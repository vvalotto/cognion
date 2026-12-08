"""Motor puro del resultado final de una comisión (`US-MF-04b`, `ADR-038`)."""

from __future__ import annotations

from decimal import Decimal
from uuid import uuid4

import pytest

from src.analytics.entities.calculo.componentes import (
    EvaluacionRealizada,
    calcular_en_vivo,
    calcular_evaluaciones,
)
from src.analytics.entities.calculo.parametros import ParametrosDeCalculo
from src.analytics.entities.calculo.politica import (
    REGISTRO_DE_POLITICAS,
    Componentes,
    PoliticaPonderadaV1,
    politica_por_id,
    redondear,
)
from src.analytics.entities.calculo.resultado import DatosDeCierre, calcular_filas
from src.analytics.entities.errors import ParametrosDeCalculoInvalidos, PoliticaDeCalculoDesconocida

pytestmark = pytest.mark.historia("US-MF-04b")

D = Decimal


class TestEvaluaciones:
    def test_una_no_realizada_cuenta_cero(self) -> None:
        estudiante, a1, a2 = uuid4(), uuid4(), uuid4()
        realizadas = {estudiante: [EvaluacionRealizada(a1, 4, 4)]}

        nota = calcular_evaluaciones([estudiante], [a1, a2], realizadas, ParametrosDeCalculo())

        assert nota[estudiante] == D(5)

    def test_no_realizada_se_excluye_si_el_parametro_lo_indica(self) -> None:
        estudiante, a1, a2 = uuid4(), uuid4(), uuid4()
        realizadas = {estudiante: [EvaluacionRealizada(a1, 3, 4)]}
        parametros = ParametrosDeCalculo(no_realizada_cuenta_cero=False)

        nota = calcular_evaluaciones([estudiante], [a1, a2], realizadas, parametros)

        assert nota[estudiante] == D("7.5")

    def test_sin_ninguna_realizada_y_excluyendo_no_hay_dato(self) -> None:
        estudiante, actividad = uuid4(), uuid4()
        parametros = ParametrosDeCalculo(no_realizada_cuenta_cero=False)

        nota = calcular_evaluaciones([estudiante], [actividad], {}, parametros)

        assert nota[estudiante] is None

    def test_una_pregunta_sin_responder_ya_viene_en_el_total(self) -> None:
        estudiante, actividad = uuid4(), uuid4()
        realizadas = {estudiante: [EvaluacionRealizada(actividad, 1, 4)]}

        nota = calcular_evaluaciones([estudiante], [actividad], realizadas, ParametrosDeCalculo())

        assert nota[estudiante] == D("2.5")

    def test_sin_actividades_el_componente_no_existe(self) -> None:
        estudiante = uuid4()

        assert calcular_evaluaciones([estudiante], [], {}, ParametrosDeCalculo()) == {
            estudiante: None
        }

    def test_ignora_evaluaciones_de_actividades_ajenas(self) -> None:
        estudiante, propia, ajena = uuid4(), uuid4(), uuid4()
        realizadas = {estudiante: [EvaluacionRealizada(ajena, 4, 4)]}

        nota = calcular_evaluaciones([estudiante], [propia], realizadas, ParametrosDeCalculo())

        assert nota[estudiante] == D(0)

    def test_una_evaluacion_sin_preguntas_vale_cero(self) -> None:
        estudiante, actividad = uuid4(), uuid4()
        realizadas = {estudiante: [EvaluacionRealizada(actividad, 0, 0)]}

        nota = calcular_evaluaciones([estudiante], [actividad], realizadas, ParametrosDeCalculo())

        assert nota[estudiante] == D(0)


class TestEnVivo:
    def test_relativo_al_maximo(self) -> None:
        a, b, c = uuid4(), uuid4(), uuid4()

        notas = calcular_en_vivo([a, b, c], [{a: 300, b: 150}])

        assert notas == {a: D(10), b: D(5), c: D(0)}

    def test_acumula_las_sesiones(self) -> None:
        a, b = uuid4(), uuid4()

        notas = calcular_en_vivo([a, b], [{a: 100, b: 200}, {a: 100}])

        assert notas == {a: D(10), b: D(10)}

    def test_quien_falta_a_una_sesion_suma_cero_en_ella(self) -> None:
        a, b = uuid4(), uuid4()

        notas = calcular_en_vivo([a, b], [{a: 100, b: 100}, {a: 100}])

        assert notas[a] == D(10)
        assert notas[b] == D(5)

    def test_si_nadie_sumo_todos_reciben_cero(self) -> None:
        a, b = uuid4(), uuid4()

        assert calcular_en_vivo([a, b], [{}]) == {a: D(0), b: D(0)}

    def test_sin_sesiones_el_componente_no_existe(self) -> None:
        a = uuid4()

        assert calcular_en_vivo([a], []) == {a: None}


class TestPolitica:
    def test_promedio_simple_con_los_pesos_por_defecto(self) -> None:
        final = PoliticaPonderadaV1().combinar(Componentes(D(8), D(6)), ParametrosDeCalculo())

        assert final == D("7.0")

    def test_si_falta_un_componente_el_otro_pesa_todo(self) -> None:
        politica = PoliticaPonderadaV1()
        parametros = ParametrosDeCalculo()

        assert politica.combinar(Componentes(D(8), None), parametros) == D("8.0")
        assert politica.combinar(Componentes(None, D(6)), parametros) == D("6.0")
        assert politica.combinar(Componentes(None, None), parametros) is None

    def test_redondea_una_sola_vez_al_final(self) -> None:
        final = PoliticaPonderadaV1().combinar(
            Componentes(D("7.25"), D("8")), ParametrosDeCalculo()
        )

        assert final == D("7.6")

    def test_mitad_hacia_arriba(self) -> None:
        assert redondear(D("0.25")) == D("0.3")
        assert redondear(D("0.35")) == D("0.4")
        assert redondear(None) is None

    def test_peso_distinto_de_la_mitad(self) -> None:
        parametros = ParametrosDeCalculo(peso_evaluaciones=D("0.8"))

        assert PoliticaPonderadaV1().combinar(Componentes(D(10), D(0)), parametros) == D("8.0")

    @pytest.mark.parametrize("peso", [D("-0.1"), D("1.1")])
    def test_el_peso_fuera_de_rango_se_rechaza(self, peso: Decimal) -> None:
        with pytest.raises(ParametrosDeCalculoInvalidos):
            ParametrosDeCalculo(peso_evaluaciones=peso)

    def test_los_parametros_viajan_como_datos(self) -> None:
        parametros = ParametrosDeCalculo(D("0.7"), False)

        assert ParametrosDeCalculo.desde_datos(parametros.como_datos()) == parametros

    def test_el_registro_resuelve_la_politica_y_rechaza_una_desconocida(self) -> None:
        assert politica_por_id("ponderada-v1") is REGISTRO_DE_POLITICAS["ponderada-v1"]
        with pytest.raises(PoliticaDeCalculoDesconocida):
            politica_por_id("inexistente")


class TestFilas:
    def test_una_fila_por_estudiante_ordenada_por_nombre(self) -> None:
        ana, beto = uuid4(), uuid4()
        actividad = uuid4()
        datos = DatosDeCierre(
            estudiantes=[(beto, "Benítez, Lucas"), (ana, "acosta, María")],
            actividades=[actividad],
            realizadas={ana: [EvaluacionRealizada(actividad, 5, 6)]},
            puntos_por_sesion=[{ana: 10, beto: 5}],
        )

        filas = calcular_filas(datos, PoliticaPonderadaV1(), ParametrosDeCalculo())

        assert [f.nombre for f in filas] == ["acosta, María", "Benítez, Lucas"]
        assert filas[0].evaluaciones == D("8.3")
        assert filas[0].en_vivo == D("10.0")
        assert filas[0].final == D("9.2")
        assert filas[1].evaluaciones == D("0.0")
        assert filas[1].en_vivo == D("5.0")
        assert filas[1].final == D("2.5")

    def test_sin_actividades_ni_sesiones_el_final_no_tiene_dato(self) -> None:
        ana = uuid4()
        datos = DatosDeCierre([(ana, "Ana")], [], {}, [])

        (fila,) = calcular_filas(datos, PoliticaPonderadaV1(), ParametrosDeCalculo())

        assert (fila.evaluaciones, fila.en_vivo, fila.final) == (None, None, None)
