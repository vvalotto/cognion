"""Reglas de la evaluación de una entrega y del tablero (`RF-30`)."""

from uuid import uuid4

import pytest

from src.trabajos_practicos.entities.errors import (
    CriteriosSinMarcar,
    EntregaYaAnulada,
    NoEvaluaAlGrupo,
    RubricaCambiada,
)
from src.trabajos_practicos.entities.evaluacion_abierta import EvaluacionAbierta
from src.trabajos_practicos.entities.evaluacion_de_entrega import (
    EvaluacionDeEntrega,
    Valor,
)
from src.trabajos_practicos.entities.historial_de_evaluacion import (
    HechoDeEvaluacion,
    RenglonDeEvaluacion,
)
from src.trabajos_practicos.entities.grupo import Firma, Grupo
from src.trabajos_practicos.entities.grupos_de_la_comision import GruposDeLaComision
from src.trabajos_practicos.entities.participantes import Participantes
from src.trabajos_practicos.entities.tablero import EstadoDeGrupo, Tablero
from src.trabajos_practicos.entities.trabajo_practico import ContenidoDeEntrega, TrabajoPractico
from tests.unit.trabajos_practicos._fakes import AHORA

pytestmark = pytest.mark.historia("US-14.2.1")

YO, OTRA, AJENO = (uuid4() for _ in range(3))
MIA, SUYA = Firma(YO, AHORA), Firma(OTRA, AHORA)
K1, K2 = uuid4(), uuid4()
I, A, S = Valor.INSUFICIENTE, Valor.ALCANZADO, Valor.SUPERADO


def evaluacion():
    return EvaluacionDeEntrega(uuid4(), uuid4())


def confirmada(firma=MIA):
    una = evaluacion()
    una.marcar(K1, A, firma)
    una.marcar(K2, S, firma)
    una.confirmar([K1, K2], firma)
    una.renglones.clear()
    return una


class TestEvaluacionDeEntrega:
    def test_cada_docente_modifica_solo_la_suya(self):
        una = evaluacion()

        una.marcar(K1, A, MIA)
        una.marcar(K1, I, SUYA)
        una.anotar("  Bien  ", MIA)

        assert una.de(YO).valores == {K1: A}
        assert una.de(YO).observacion == "Bien"
        assert una.de(OTRA).valores == {K1: I}
        assert una.de(OTRA).observacion == ""

    def test_consultar_a_quien_no_empezo_no_lo_agrega(self):
        una = evaluacion()

        assert una.de(YO).valores == {}
        assert una.por_docente == {}

    def test_antes_de_confirmar_no_hay_historial(self):
        una = evaluacion()

        una.marcar(K1, A, MIA)
        una.marcar(K1, S, MIA)
        una.anotar("Bien", MIA)

        assert una.renglones == []

    def test_no_se_confirma_con_criterios_sin_marcar(self):
        una = evaluacion()
        una.marcar(K1, A, MIA)

        with pytest.raises(CriteriosSinMarcar) as error:
            una.confirmar([K1, K2], MIA)

        assert error.value.detalle() == {
            "codigo": "criterios_sin_marcar",
            "mensaje": "Falta marcar un criterio.",
            "criterios": [str(K2)],
        }
        assert una.confirmaron() == set()

    def test_el_mensaje_cuenta_los_que_faltan_en_orden(self):
        with pytest.raises(CriteriosSinMarcar, match="Falta marcar 2 criterios") as error:
            evaluacion().confirmar([K2, K1], MIA)

        assert error.value.criterios == [K2, K1]

    def test_confirmar_dos_veces_deja_un_solo_renglon(self):
        una = evaluacion()
        una.marcar(K1, A, MIA)

        una.confirmar([K1], MIA)
        una.confirmar([K1], MIA)

        assert una.confirmaron() == {YO}
        assert una.renglones == [RenglonDeEvaluacion(HechoDeEvaluacion.EVALUACION_CONFIRMADA, MIA)]

    def test_corregir_despues_de_confirmar_guarda_el_antes_y_el_despues(self):
        una = confirmada()

        una.marcar(K1, S, MIA)
        una.anotar("Mejoró", MIA)

        assert una.renglones == [
            RenglonDeEvaluacion(HechoDeEvaluacion.CRITERIO_CORREGIDO, MIA, A, S, K1),
            RenglonDeEvaluacion(HechoDeEvaluacion.OBSERVACION_CORREGIDA, MIA, "", "Mejoró"),
        ]
        assert una.confirmaron() == {YO}

    def test_repetir_lo_mismo_despues_de_confirmar_no_deja_renglones(self):
        una = confirmada()

        una.marcar(K1, A, MIA)
        una.anotar("", MIA)

        assert una.renglones == []


@pytest.fixture
def grupos():
    """Una comisión con dos docentes; el Grupo 1 es de los dos y el Grupo 2, de la otra."""
    comision = uuid4()
    trabajo = TrabajoPractico.definir(uuid4(), "TP", YO, AHORA)
    trabajo.agregar_entrega(ContenidoDeEntrega.crear("Diseño", "", ["Uno", "Dos"]))
    trabajo.aplicar_a(comision)
    uno = Grupo(uuid4(), trabajo.id, comision, 1, docentes={YO, OTRA})
    dos = Grupo(uuid4(), trabajo.id, comision, 2, docentes={OTRA})
    docentes = {YO: "Yo", OTRA: "Otra"}
    return GruposDeLaComision(trabajo, comision, Participantes({}, docentes), [uno, dos], MIA)


def abrir(grupos, indice=0):
    grupo, entrega = grupos.grupos[indice], grupos.trabajo.entregas[0]
    return EvaluacionAbierta(grupos, grupo, entrega, EvaluacionDeEntrega(grupo.id, entrega.id))


class TestEvaluacionAbierta:
    def test_solo_la_modifica_quien_la_tiene_asignada(self, grupos):
        abrir(grupos).exigir_que_pueda_modificar()
        with pytest.raises(NoEvaluaAlGrupo):
            abrir(grupos, 1).exigir_que_pueda_modificar()

    def test_el_cambio_en_una_entrega_manda(self, grupos):
        entrega = grupos.trabajo.entregas[0]
        grupos.grupos[0].cambios_por_entrega = {entrega.id: {OTRA}}

        with pytest.raises(NoEvaluaAlGrupo):
            abrir(grupos).exigir_que_me_toque()

    def test_quien_dejo_la_comision_ya_no_evalua(self, grupos):
        grupos.grupos[0].docentes.add(AJENO)

        assert abrir(grupos).evaluadores() == {YO, OTRA}
        assert abrir(grupos).otros_evaluadores() == {OTRA}

    def test_anulada_no_se_modifica(self, grupos):
        entrega = grupos.trabajo.entregas[0]
        grupos.trabajo.anular_entrega(entrega.id, grupos.comision_id, YO, AHORA)

        with pytest.raises(EntregaYaAnulada):
            abrir(grupos).exigir_que_pueda_modificar()

    def test_un_criterio_que_no_esta_en_la_rubrica(self, grupos):
        with pytest.raises(RubricaCambiada):
            abrir(grupos).marcar(uuid4(), A)

    def test_confirmar_deja_fija_la_rubrica(self, grupos):
        abierta = abrir(grupos)
        for criterio in abierta.entrega.criterios:
            abierta.marcar(criterio.id, A)
        abierta.anotar("Bien")
        assert not abierta.entrega.rubrica_fija

        abierta.confirmar()

        assert abierta.mia.confirmada and abierta.mia.observacion == "Bien"
        assert grupos.trabajo.entregas[0].rubrica_fija

    def test_si_falta_un_criterio_la_rubrica_no_queda_fija(self, grupos):
        with pytest.raises(CriteriosSinMarcar):
            abrir(grupos).confirmar()

        assert not grupos.trabajo.entregas[0].rubrica_fija


class TestTablero:
    def _tablero(self, grupos, *quienes, indice=0, marcas=2):
        """Un tablero donde esos docentes marcaron `marcas` criterios; confirma si son los dos."""
        grupo, entrega = grupos.grupos[indice], grupos.trabajo.entregas[0]
        criterios = [c.id for c in entrega.criterios]
        una = EvaluacionDeEntrega(grupo.id, entrega.id)
        for firma in quienes:
            for criterio in criterios[:marcas]:
                una.marcar(criterio, A, firma)
            if marcas == len(criterios):
                una.confirmar(criterios, firma)
        return Tablero(grupos, entrega.id, {grupo.id: una} if quienes else {})

    def test_mis_grupos(self, grupos):
        mio = grupos.grupos[0]

        assert self._tablero(grupos).estado_de(mio) == EstadoDeGrupo.SIN_EMPEZAR
        a_medias = self._tablero(grupos, MIA, marcas=1)
        assert a_medias.estado_de(mio) == EstadoDeGrupo.A_MEDIAS
        assert a_medias.marcados(mio) == 1
        # Que la otra haya confirmado no cambia que a mí me falta.
        assert self._tablero(grupos, SUYA).estado_de(mio) == EstadoDeGrupo.SIN_EMPEZAR
        assert self._tablero(grupos, MIA).estado_de(mio) == EstadoDeGrupo.FALTA_OTRO_DOCENTE
        assert self._tablero(grupos, MIA, SUYA).estado_de(mio) == EstadoDeGrupo.LISTA_PARA_CERRAR

    def test_los_de_otros(self, grupos):
        ajeno = grupos.grupos[1]

        assert not self._tablero(grupos).me_toca(ajeno)
        assert self._tablero(grupos).estado_de(ajeno) == EstadoDeGrupo.SIN_EVALUAR
        confirmada = self._tablero(grupos, SUYA, indice=1)
        assert confirmada.estado_de(ajeno) == EstadoDeGrupo.CON_CONFIRMACIONES

    def test_quien_confirmo_y_ya_no_esta_asignado_no_se_cuenta(self, grupos):
        grupos.grupos[0].docentes = {YO}

        tablero = self._tablero(grupos, MIA, SUYA)

        assert tablero.estado_de(grupos.grupos[0]) == EstadoDeGrupo.LISTA_PARA_CERRAR
