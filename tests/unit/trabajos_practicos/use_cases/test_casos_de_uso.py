"""Casos de uso de Trabajos prácticos: qué guardan y a quién se lo permiten."""

from __future__ import annotations

from uuid import uuid4

import pytest

from src.trabajos_practicos.entities.errors import (
    ComisionConTrabajo,
    ComisionDeOtraMateria,
    ComisionNoAdmiteCambios,
    ComisionNoExiste,
    DocenteNoEsDeLaComision,
    DocenteNoEsDeLaMateria,
    FiltroInvalido,
    PesosInvalidos,
    RubricaInvalida,
    TrabajoNoAplicado,
    TrabajoPracticoNoExiste,
)
from src.trabajos_practicos.entities.trabajo_practico import Pesos
from src.trabajos_practicos.use_cases.anular_entrega import AnularEntregaUseCase
from src.trabajos_practicos.use_cases.cambiar_trabajo_practico import CambiarTrabajoPracticoUseCase
from src.trabajos_practicos.use_cases.consultar_trabajos_practicos import (
    ListarTrabajosPracticosUseCase,
    ObtenerTrabajoPracticoUseCase,
)
from src.trabajos_practicos.use_cases.definir_entregas import (
    AgregarEntregaUseCase,
    CambiarEntregaUseCase,
)
from src.trabajos_practicos.use_cases.definir_trabajo_practico import DefinirTrabajoPracticoUseCase
from src.trabajos_practicos.use_cases.detalle_de_trabajo import DetalleDeTrabajoService
from src.trabajos_practicos.use_cases.guarda_de_nota_final import GuardaDeNotaFinal
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoDeEntrega,
    PedidoEnComision,
    PedidoSobreTrabajo,
)
from src.trabajos_practicos.use_cases.permisos import PermisosDeComision, PermisosDeTrabajo
from src.trabajos_practicos.use_cases.usar_en_otra_comision import (
    AplicarAComisionUseCase,
    CopiarTrabajoPracticoUseCase,
)
from tests.unit.trabajos_practicos._fakes import (
    AHORA,
    FakeComisiones,
    FakeFinales,
    FakeGrupos,
    FakeMaterias,
    FakeTrabajos,
    RelojFijo,
)

pytestmark = pytest.mark.historia("US-14.1.1")


class Escenario:
    """Una materia con un docente y una comisión abierta."""

    def __init__(self) -> None:
        self.repo, self.comisiones = FakeTrabajos(), FakeComisiones()
        self.de_comision = PermisosDeComision(self.comisiones)
        self.permisos = PermisosDeTrabajo(self.repo, self.de_comision)
        self.grupos = FakeGrupos()
        self.finales = FakeFinales(self.grupos)
        self.guarda = GuardaDeNotaFinal(self.finales, self.comisiones)
        self.materia, self.docente = uuid4(), uuid4()
        self.comision = self.comisiones.agregar(self.materia, self.docente)

    async def definir(self, comision=None, docente=None, nombre="TP"):
        caso = DefinirTrabajoPracticoUseCase(self.repo, self.de_comision, RelojFijo())
        return await caso.execute(docente or self.docente, comision or self.comision, nombre)

    async def con_entrega(self):
        trabajo = await self.definir()
        return await AgregarEntregaUseCase(self.repo, self.permisos, self.guarda).execute(
            self.entrega(trabajo.id)
        )

    def entrega(self, trabajo_id, criterios=("Claridad",), docente=None):
        return PedidoDeEntrega(
            docente or self.docente, trabajo_id, "Propuesta", "", list(criterios)
        )

    def en(self, trabajo_id, comision, docente=None):
        return PedidoEnComision(docente or self.docente, trabajo_id, comision)

    def sobre(self, trabajo_id, docente=None):
        return PedidoSobreTrabajo(docente or self.docente, trabajo_id)


@pytest.fixture
def e():
    return Escenario()


class TestDefinir:
    async def test_lo_crea_sin_entregas_y_lo_aplica_a_la_comision(self, e):
        trabajo = await e.definir()

        guardado = e.repo.trabajos[trabajo.id]
        assert (guardado.materia_id, guardado.creado_por, guardado.creado_en) == (
            e.materia,
            e.docente,
            AHORA,
        )
        assert guardado.entregas == []
        assert [a.comision_id for a in guardado.aplicaciones] == [e.comision]

    async def test_una_comision_tiene_uno_solo(self, e):
        await e.definir()

        with pytest.raises(ComisionConTrabajo):
            await e.definir()

    async def test_rechaza_la_comision_inexistente_ajena_o_no_abierta(self, e):
        with pytest.raises(ComisionNoExiste):
            await e.definir(comision=uuid4())
        with pytest.raises(DocenteNoEsDeLaComision):
            await e.definir(docente=uuid4())
        with pytest.raises(ComisionNoAdmiteCambios):
            await e.definir(e.comisiones.agregar(e.materia, e.docente, abierta=False))


class TestListar:
    def caso(self, e):
        return ListarTrabajosPracticosUseCase(e.repo, e.de_comision)

    async def test_de_la_comision_ninguno_o_uno(self, e):
        assert await self.caso(e).execute(e.docente, e.comision, None) == []
        trabajo = await e.definir()
        (visto,) = await self.caso(e).execute(e.docente, e.comision, None)
        assert visto.id == trabajo.id

    async def test_de_la_materia_todos(self, e):
        await e.definir()
        await e.definir(e.comisiones.agregar(e.materia, e.docente))

        assert len(await self.caso(e).execute(e.docente, None, e.materia)) == 2

    async def test_exige_un_filtro_y_solo_uno(self, e):
        with pytest.raises(FiltroInvalido):
            await self.caso(e).execute(e.docente, None, None)
        with pytest.raises(FiltroInvalido):
            await self.caso(e).execute(e.docente, e.comision, e.materia)

    async def test_solo_lo_propio(self, e):
        with pytest.raises(DocenteNoEsDeLaComision):
            await self.caso(e).execute(uuid4(), e.comision, None)
        with pytest.raises(DocenteNoEsDeLaMateria):
            await self.caso(e).execute(uuid4(), None, e.materia)


class TestObtener:
    async def test_lo_ve_cualquier_docente_de_la_materia(self, e):
        trabajo, colega = await e.definir(), uuid4()
        e.comisiones.agregar(e.materia, colega)
        caso = ObtenerTrabajoPracticoUseCase(e.permisos)

        assert (await caso.execute(e.sobre(trabajo.id, colega))).id == trabajo.id
        with pytest.raises(DocenteNoEsDeLaMateria):
            await caso.execute(e.sobre(trabajo.id, uuid4()))
        with pytest.raises(TrabajoPracticoNoExiste):
            await caso.execute(e.sobre(uuid4()))

    async def test_se_consulta_aunque_la_comision_este_cerrada(self, e):
        trabajo = await e.definir()
        e.comisiones.cerrar(e.comision)

        assert await ObtenerTrabajoPracticoUseCase(e.permisos).execute(e.sobre(trabajo.id))


class TestCambiar:
    def caso(self, e):
        return CambiarTrabajoPracticoUseCase(e.repo, e.permisos, e.guarda)

    async def test_cambia_solo_lo_que_viene(self, e):
        trabajo = await e.definir()

        await self.caso(e).execute(e.sobre(trabajo.id), "Otro", None)
        assert e.repo.trabajos[trabajo.id].pesos == Pesos(70, 20, 10)
        await self.caso(e).execute(e.sobre(trabajo.id), None, (50, 30, 20))

        guardado = e.repo.trabajos[trabajo.id]
        assert (guardado.nombre, guardado.pesos) == ("Otro", Pesos(50, 30, 20))
        assert e.repo.bloqueados == [trabajo.id, trabajo.id]

    async def test_con_pesos_invalidos_no_guarda_nada(self, e):
        trabajo = await e.definir()

        with pytest.raises(PesosInvalidos):
            await self.caso(e).execute(e.sobre(trabajo.id), "Otro", (50, 30, 10))

        assert e.repo.trabajos[trabajo.id].nombre == "TP"

    async def test_se_puede_mientras_quede_una_comision_abierta(self, e):
        trabajo = await e.definir()
        otra = e.comisiones.agregar(e.materia, e.docente)
        await AplicarAComisionUseCase(e.repo, e.permisos).execute(e.en(trabajo.id, otra))
        e.comisiones.cerrar(e.comision)

        await self.caso(e).execute(e.sobre(trabajo.id), "Con una abierta", None)
        e.comisiones.cerrar(otra)

        with pytest.raises(ComisionNoAdmiteCambios):
            await self.caso(e).execute(e.sobre(trabajo.id), "Sin ninguna", None)


class TestEntregas:
    async def test_agregar_y_cambiar(self, e):
        trabajo = await e.con_entrega()
        entrega = trabajo.entregas[0]

        await CambiarEntregaUseCase(e.repo, e.permisos).execute(
            entrega.id, e.entrega(trabajo.id, ["Alcance", "Riesgos"])
        )

        assert e.repo.trabajos[trabajo.id].entregas[0].textos() == ("Alcance", "Riesgos")

    async def test_sin_criterios_no_se_agrega(self, e):
        trabajo = await e.definir()

        with pytest.raises(RubricaInvalida):
            await AgregarEntregaUseCase(e.repo, e.permisos, e.guarda).execute(
                e.entrega(trabajo.id, [])
            )

        assert e.repo.trabajos[trabajo.id].entregas == []

    async def test_un_docente_de_otra_materia_no_agrega(self, e):
        trabajo = await e.definir()

        with pytest.raises(DocenteNoEsDeLaMateria):
            await AgregarEntregaUseCase(e.repo, e.permisos, e.guarda).execute(
                e.entrega(trabajo.id, docente=uuid4())
            )


class TestAnular:
    def caso(self, e):
        return AnularEntregaUseCase(e.repo, e.permisos, e.guarda, RelojFijo())

    async def test_guarda_quien_y_cuando(self, e):
        trabajo = await e.con_entrega()

        await self.caso(e).execute(e.en(trabajo.id, e.comision), trabajo.entregas[0].id)

        (anulacion,) = e.repo.trabajos[trabajo.id].aplicaciones[0].anulaciones
        assert (anulacion.docente_id, anulacion.anulada_en) == (e.docente, AHORA)

    async def test_un_colega_de_la_materia_no_anula_en_mi_comision(self, e):
        trabajo, colega = await e.con_entrega(), uuid4()
        e.comisiones.agregar(e.materia, colega)

        with pytest.raises(DocenteNoEsDeLaComision):
            await self.caso(e).execute(e.en(trabajo.id, e.comision, colega), trabajo.entregas[0].id)

    async def test_no_donde_no_esta_aplicado_ni_en_una_cerrada(self, e):
        trabajo = await e.con_entrega()
        otra = e.comisiones.agregar(e.materia, e.docente)

        with pytest.raises(TrabajoNoAplicado):
            await self.caso(e).execute(e.en(trabajo.id, otra), trabajo.entregas[0].id)
        e.comisiones.cerrar(e.comision)
        with pytest.raises(ComisionNoAdmiteCambios):
            await self.caso(e).execute(e.en(trabajo.id, e.comision), trabajo.entregas[0].id)


class TestOtraComision:
    async def test_aplicar_usa_el_mismo_trabajo(self, e):
        trabajo = await e.con_entrega()
        otra = e.comisiones.agregar(e.materia, e.docente)

        await AplicarAComisionUseCase(e.repo, e.permisos).execute(e.en(trabajo.id, otra))

        assert len(e.repo.trabajos) == 1
        assert len(e.repo.trabajos[trabajo.id].aplicaciones) == 2

    async def test_copiar_crea_otro_y_no_bloquea_el_original(self, e):
        trabajo = await e.con_entrega()
        e.comisiones.cerrar(e.comision)
        e.repo.bloqueados.clear()
        nueva = e.comisiones.agregar(e.materia, e.docente)

        copia = await CopiarTrabajoPracticoUseCase(e.repo, e.permisos, RelojFijo()).execute(
            e.en(trabajo.id, nueva)
        )

        assert copia.id != trabajo.id and len(e.repo.trabajos) == 2
        assert [a.comision_id for a in copia.aplicaciones] == [nueva]
        assert e.repo.bloqueados == []

    async def test_el_destino_es_propio_de_la_materia_y_abierto(self, e):
        trabajo = await e.con_entrega()
        casos = {
            e.comisiones.agregar(uuid4(), e.docente): ComisionDeOtraMateria,
            e.comisiones.agregar(e.materia, None): DocenteNoEsDeLaComision,
            e.comisiones.agregar(e.materia, e.docente, abierta=False): ComisionNoAdmiteCambios,
            uuid4(): ComisionNoExiste,
        }

        for caso in (
            AplicarAComisionUseCase(e.repo, e.permisos),
            CopiarTrabajoPracticoUseCase(e.repo, e.permisos, RelojFijo()),
        ):
            for destino, error in casos.items():
                with pytest.raises(error):
                    await caso.execute(e.en(trabajo.id, destino))


async def test_el_detalle_suma_el_nombre_de_la_materia_y_las_comisiones(e):
    trabajo = await e.definir()

    detalle = await DetalleDeTrabajoService(
        FakeMaterias({e.materia: "Ingeniería de Software"}), e.comisiones
    ).armar(trabajo)

    assert detalle.materia_nombre == "Ingeniería de Software"
    assert detalle.comisiones == {e.comision: e.comisiones.comisiones[e.comision]}
