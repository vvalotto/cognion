"""Reglas del agregado `TrabajoPractico` (INV-TP-01 a 04, 16 y 17)."""

from uuid import uuid4

import pytest

from src.trabajos_practicos.entities.errors import (
    ComisionConTrabajo,
    EntregaNoExiste,
    EntregaYaAnulada,
    NombreVacio,
    PesosInvalidos,
    RubricaFija,
    RubricaInvalida,
    TrabajoNoAplicado,
)
from src.trabajos_practicos.entities.trabajo_practico import (
    ContenidoDeEntrega,
    Pesos,
    TrabajoPractico,
)
from tests.unit.trabajos_practicos._fakes import AHORA

pytestmark = pytest.mark.historia("US-14.1.1")


def contenido(nombre="Propuesta", consigna="", criterios=("Claridad", "Alcance")):
    return ContenidoDeEntrega.crear(nombre, consigna, list(criterios))


@pytest.fixture
def trabajo():
    nuevo = TrabajoPractico.definir(uuid4(), "TP integrador", uuid4(), AHORA)
    nuevo.agregar_entrega(contenido())
    nuevo.agregar_entrega(contenido("Diseño"))
    return nuevo


class TestPesos:
    def test_por_defecto_son_70_20_10(self, trabajo):
        assert trabajo.pesos == Pesos(70, 20, 10)

    @pytest.mark.parametrize("pesos", [(100, 0, 0), (0, 0, 100), (34, 33, 33)])
    def test_admite_cualquier_reparto_que_sume_100(self, pesos):
        assert Pesos(*pesos)

    @pytest.mark.parametrize("pesos", [(60, 20, 10), (70, 20, 11), (110, -10, 0), (0, 0, 0)])
    def test_rechaza_los_que_no_suman_100_o_son_negativos(self, pesos):
        with pytest.raises(PesosInvalidos):
            Pesos(*pesos)


class TestNombre:
    @pytest.mark.parametrize("nombre", ["", "   "])
    def test_no_puede_estar_vacio(self, nombre, trabajo):
        with pytest.raises(NombreVacio):
            TrabajoPractico.definir(uuid4(), nombre, uuid4(), AHORA)
        with pytest.raises(NombreVacio):
            trabajo.cambiar(nombre, Pesos())
        with pytest.raises(NombreVacio):
            contenido(nombre)

    def test_se_guarda_sin_espacios_alrededor(self, trabajo):
        trabajo.cambiar("  Otro ", Pesos(50, 30, 20))

        assert (trabajo.nombre, trabajo.pesos) == ("Otro", Pesos(50, 30, 20))


class TestEntregas:
    def test_se_agregan_al_final(self, trabajo):
        trabajo.agregar_entrega(contenido("Cierre"))

        assert [e.nombre for e in trabajo.entregas] == ["Propuesta", "Diseño", "Cierre"]

    @pytest.mark.parametrize("criterios", [[], [""], ["Claridad", "  "]])
    def test_la_rubrica_necesita_criterios_con_texto(self, criterios):
        with pytest.raises(RubricaInvalida):
            contenido(criterios=criterios)

    def test_con_la_misma_rubrica_los_criterios_conservan_su_identificador(self, trabajo):
        entrega = trabajo.entregas[0]
        antes = list(entrega.criterios)

        trabajo.cambiar_entrega(entrega.id, contenido("Otro nombre", "Nueva consigna"))

        assert entrega.criterios == antes
        assert (entrega.nombre, entrega.consigna) == ("Otro nombre", "Nueva consigna")

    def test_cambiar_la_rubrica_reemplaza_los_criterios(self, trabajo):
        entrega = trabajo.entregas[0]

        trabajo.cambiar_entrega(entrega.id, contenido(criterios=["Uno solo"]))

        assert entrega.textos() == ("Uno solo",)

    def test_con_la_rubrica_fija_no_cambia_nada(self, trabajo):
        entrega = trabajo.entregas[0]
        entrega.rubrica_fija = True

        with pytest.raises(RubricaFija) as error:
            trabajo.cambiar_entrega(entrega.id, contenido("Otro"))

        assert error.value.codigo == "rubrica_fija"
        assert entrega.nombre == "Propuesta"

    def test_una_entrega_ajena_no_existe(self, trabajo):
        with pytest.raises(EntregaNoExiste):
            trabajo.cambiar_entrega(uuid4(), contenido())


class TestComisiones:
    def test_no_se_aplica_dos_veces_a_la_misma(self, trabajo):
        comision = uuid4()
        trabajo.aplicar_a(comision)

        with pytest.raises(ComisionConTrabajo):
            trabajo.aplicar_a(comision)

    def test_anular_vale_solo_en_esa_comision_y_dice_quien_y_cuando(self, trabajo):
        una, otra, docente = uuid4(), uuid4(), uuid4()
        trabajo.aplicar_a(una)
        trabajo.aplicar_a(otra)
        entrega = trabajo.entregas[0]

        trabajo.anular_entrega(entrega.id, una, docente, AHORA)

        (anulacion,) = trabajo.aplicacion_en(una).anulaciones
        assert (anulacion.entrega_id, anulacion.docente_id, anulacion.anulada_en) == (
            entrega.id,
            docente,
            AHORA,
        )
        assert trabajo.aplicacion_en(otra).anulaciones == []
        assert len(trabajo.entregas) == 2

    def test_no_se_anula_dos_veces(self, trabajo):
        comision = uuid4()
        trabajo.aplicar_a(comision)
        trabajo.anular_entrega(trabajo.entregas[0].id, comision, uuid4(), AHORA)

        with pytest.raises(EntregaYaAnulada):
            trabajo.anular_entrega(trabajo.entregas[0].id, comision, uuid4(), AHORA)

    def test_no_se_anula_donde_no_esta_aplicado(self, trabajo):
        with pytest.raises(TrabajoNoAplicado):
            trabajo.anular_entrega(trabajo.entregas[0].id, uuid4(), uuid4(), AHORA)


def test_la_copia_lleva_el_contenido_y_no_lo_que_paso_en_la_cursada(trabajo):
    comision, docente = uuid4(), uuid4()
    trabajo.cambiar("TP 2026", Pesos(60, 30, 10))
    trabajo.aplicar_a(comision)
    trabajo.entregas[0].rubrica_fija = True
    trabajo.anular_entrega(trabajo.entregas[1].id, comision, uuid4(), AHORA)

    copia = trabajo.copiar(docente, AHORA)

    assert (copia.nombre, copia.pesos, copia.materia_id) == (
        "TP 2026",
        Pesos(60, 30, 10),
        trabajo.materia_id,
    )
    assert [(e.nombre, e.textos()) for e in copia.entregas] == [
        (e.nombre, e.textos()) for e in trabajo.entregas
    ]
    assert copia.creado_por == docente and copia.aplicaciones == []
    assert not any(e.rubrica_fija for e in copia.entregas)
    ids = {e.id for e in trabajo.entregas} | {c.id for e in trabajo.entregas for c in e.criterios}
    assert ids.isdisjoint(
        {e.id for e in copia.entregas} | {c.id for e in copia.entregas for c in e.criterios}
    )
