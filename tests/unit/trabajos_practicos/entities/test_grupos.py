"""Reglas de los grupos de una comisión (INV-TP-05 a 07, 18)."""

from uuid import uuid4

import pytest

from src.trabajos_practicos.entities.errors import (
    DocenteAjeno,
    EntregaNoExiste,
    EntregaYaAnulada,
    EstudianteNoInscripto,
    EvaluacionEmpezada,
    GrupoNoExiste,
    NoIntegraElGrupo,
    SinDocentes,
    SinEstudiantes,
    UnicoIntegrante,
    YaTieneGrupo,
)
from src.trabajos_practicos.entities.grupo import Asignacion, Firma, Hecho, Renglon
from src.trabajos_practicos.entities.grupos_de_la_comision import GruposDeLaComision
from src.trabajos_practicos.entities.participantes import Participantes
from src.trabajos_practicos.entities.trabajo_practico import ContenidoDeEntrega, TrabajoPractico
from tests.unit.trabajos_practicos._fakes import AHORA

pytestmark = pytest.mark.historia("US-14.1.2")

ANA, BRUNO, CARLA, DIEGO = (uuid4() for _ in range(4))
YO, OTRA = uuid4(), uuid4()
COMISION = uuid4()
FIRMA = Firma(YO, AHORA)


@pytest.fixture
def grupos():
    trabajo = TrabajoPractico.definir(uuid4(), "TP", YO, AHORA)
    for nombre in ("Propuesta", "Diseño"):
        trabajo.agregar_entrega(ContenidoDeEntrega.crear(nombre, "", ["A"]))
    trabajo.aplicar_a(COMISION)
    personas = Participantes(
        {ANA: "Ana", BRUNO: "Bruno", CARLA: "Carla", DIEGO: "Diego"}, {YO: "Yo", OTRA: "Otra"}
    )
    return GruposDeLaComision(trabajo, COMISION, personas, [], FIRMA)


def dar_de_baja(grupos, quien):
    del grupos.participantes.estudiantes[quien]


class TestArmar:
    def test_numera_y_deja_a_los_demas_sin_grupo(self, grupos):
        uno, dos = grupos.armar([ANA, BRUNO]), grupos.armar([CARLA])

        assert (uno.numero, dos.numero) == (1, 2)
        assert (uno.trabajo_id, uno.comision_id) == (grupos.trabajo.id, COMISION)
        assert grupos.sin_grupo() == {DIEGO}

    def test_necesita_estudiantes_inscriptos(self, grupos):
        with pytest.raises(SinEstudiantes):
            grupos.armar([])
        with pytest.raises(EstudianteNoInscripto):
            grupos.armar([ANA, uuid4()])
        assert grupos.grupos == []

    def test_nombra_a_los_que_ya_tienen_grupo(self, grupos):
        grupos.armar([ANA, BRUNO])

        with pytest.raises(YaTieneGrupo, match="Ana, Bruno") as error:
            grupos.armar([BRUNO, CARLA, ANA])

        assert error.value.codigo == "ya_tiene_grupo"
        assert "Carla" not in str(error.value)

    def test_quien_se_dio_de_baja_sigue_figurando_y_no_cuenta_como_sin_grupo(self, grupos):
        grupos.armar([ANA, BRUNO])
        dar_de_baja(grupos, BRUNO)
        assert grupos.sin_grupo() == {CARLA, DIEGO}

        grupos.participantes.estudiantes[BRUNO] = "Bruno"
        with pytest.raises(YaTieneGrupo):
            grupos.armar([BRUNO])


class TestSumar:
    def test_suma_y_anota_quienes_eran_y_quienes_son(self, grupos):
        grupo = grupos.armar([ANA])
        grupos.sumar(grupo.id, [BRUNO])

        assert grupo.integrantes == {ANA, BRUNO}
        assert grupo.renglones == [
            Renglon(Hecho.GRUPO_ARMADO, FIRMA, frozenset(), frozenset({ANA})),
            Renglon(Hecho.ESTUDIANTES_SUMADOS, FIRMA, frozenset({ANA}), frozenset({ANA, BRUNO})),
        ]

    def test_con_una_evaluacion_confirmada_no_se_suma_ni_se_arma(self, grupos):
        uno, dos = grupos.armar([ANA, BRUNO]), grupos.armar([CARLA])
        grupos.evaluacion_empezada = True

        with pytest.raises(EvaluacionEmpezada):
            grupos.sumar(uno.id, [DIEGO])
        with pytest.raises(EvaluacionEmpezada):
            grupos.armar([DIEGO])

        grupos.cambiar_de_grupo(uno.id, dos.id, BRUNO)
        assert dos.integrantes == {BRUNO, CARLA}

    def test_el_grupo_tiene_que_existir(self, grupos):
        with pytest.raises(GrupoNoExiste):
            grupos.sumar(uuid4(), [ANA])


class TestCambiarDeGrupo:
    def test_lo_anota_en_los_dos_grupos(self, grupos):
        uno, dos = grupos.armar([ANA, BRUNO]), grupos.armar([CARLA])

        assert grupos.cambiar_de_grupo(uno.id, dos.id, BRUNO) == (uno, dos)

        assert (uno.integrantes, dos.integrantes) == ({ANA}, {BRUNO, CARLA})
        for grupo in (uno, dos):
            assert grupo.renglones[-1].hecho is Hecho.ESTUDIANTE_CAMBIADO

    def test_el_unico_integrante_no_se_cambia(self, grupos):
        uno, dos = grupos.armar([ANA, BRUNO]), grupos.armar([CARLA])
        dar_de_baja(grupos, ANA)

        with pytest.raises(UnicoIntegrante):
            grupos.cambiar_de_grupo(uno.id, dos.id, BRUNO)
        assert uno.integrantes == {ANA, BRUNO}

    def test_tiene_que_integrarlo_y_pasar_a_otro(self, grupos):
        uno, dos = grupos.armar([ANA, BRUNO]), grupos.armar([CARLA])

        for origen, destino, quien in ((uno, dos, CARLA), (uno, uno, ANA)):
            with pytest.raises(NoIntegraElGrupo):
                grupos.cambiar_de_grupo(origen.id, destino.id, quien)
        with pytest.raises(GrupoNoExiste):
            grupos.cambiar_de_grupo(uno.id, uuid4(), ANA)


class TestDocentes:
    def test_el_cambio_en_una_entrega_no_toca_las_demas(self, grupos):
        grupo = grupos.armar([ANA])
        primera, segunda = (e.id for e in grupos.trabajo.entregas)
        grupos.asignar(grupo.id, Asignacion.crear([YO, OTRA], None))
        grupos.asignar(grupo.id, Asignacion.crear([OTRA], primera))

        assert grupo.docentes_de(primera) == {OTRA}
        assert grupo.docentes_de(segunda) == {YO, OTRA}

        grupos.quitar_cambio(grupo.id, primera)
        assert grupo.docentes_de(primera) == {YO, OTRA}
        assert [(r.entrega_id, r.anterior, r.nuevo) for r in grupo.renglones[1:]] == [
            (None, frozenset(), frozenset({YO, OTRA})),
            (primera, frozenset(), frozenset({OTRA})),
            (primera, frozenset({OTRA}), frozenset()),
        ]

    def test_un_grupo_puede_quedar_sin_docentes_y_una_entrega_no(self, grupos):
        grupo = grupos.armar([ANA])
        grupos.asignar(grupo.id, Asignacion.crear([YO], None))
        grupos.asignar(grupo.id, Asignacion.crear([], None))
        assert grupo.docentes == set()

        with pytest.raises(SinDocentes):
            Asignacion.crear([], uuid4())

    def test_lo_que_no_cambia_nada_no_se_anota(self, grupos):
        grupo = grupos.armar([ANA])
        entrega = grupos.trabajo.entregas[0].id
        grupos.asignar(grupo.id, Asignacion.crear([YO], None))
        antes = list(grupo.renglones)

        grupos.asignar(grupo.id, Asignacion.crear([YO], None))
        grupos.quitar_cambio(grupo.id, entrega)

        assert grupo.renglones == antes

    def test_rechaza_al_docente_ajeno_y_la_entrega_que_no_vale(self, grupos):
        grupo = grupos.armar([ANA])
        entrega = grupos.trabajo.entregas[0].id
        with pytest.raises(DocenteAjeno):
            grupos.asignar(grupo.id, Asignacion.crear([uuid4()], None))
        with pytest.raises(EntregaNoExiste):
            grupos.asignar(grupo.id, Asignacion.crear([YO], uuid4()))

        grupos.trabajo.anular_entrega(entrega, COMISION, YO, AHORA)
        with pytest.raises(EntregaYaAnulada):
            grupos.asignar(grupo.id, Asignacion.crear([YO], entrega))
        assert grupo.docentes == set()


def test_el_error_de_la_base_no_sabe_los_nombres():
    assert str(YaTieneGrupo()) == "Ya tienen grupo: alguno de los estudiantes."
