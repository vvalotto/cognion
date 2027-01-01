"""Cargar, cerrar y reabrir la nota final; qué ve cada docente y qué bloquea (`RF-32`, `RF-33`)."""

from uuid import uuid4

import pytest

from src.trabajos_practicos.entities.errors import (
    ComisionNoAdmiteCambios,
    DocenteNoEsDeLaComision,
    EstudianteNoIntegra,
    NoEvaluaAlGrupo,
    NotaCambiada,
    NotaFinalCerrada,
    NotasPendientes,
)
from src.trabajos_practicos.entities.evaluacion_final import EvaluacionFinal, FinalDeEstudiante
from src.trabajos_practicos.entities.grupo import Firma
from src.trabajos_practicos.interface_adapters.presenters.final_presenter import (
    presentar_final,
    presentar_tablero_final,
)
from src.trabajos_practicos.use_cases.anular_entrega import AnularEntregaUseCase
from src.trabajos_practicos.use_cases.armar_grupos import (
    CambiarDeGrupoUseCase,
    SumarEstudiantesUseCase,
)
from src.trabajos_practicos.use_cases.cambiar_trabajo_practico import CambiarTrabajoPracticoUseCase
from src.trabajos_practicos.use_cases.cerrar_final import (
    CerrarFinalUseCase,
    ConsultarFinalUseCase,
    ConsultarTableroFinalUseCase,
    ReabrirFinalUseCase,
)
from src.trabajos_practicos.use_cases.definir_entregas import (
    AgregarEntregaUseCase,
)
from src.trabajos_practicos.use_cases.evaluar_final import (
    EvaluarMaterialUseCase,
    MarcarAusenciaUseCase,
    PonerOralUseCase,
)
from src.trabajos_practicos.use_cases.finales_service import FinalesService
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoDeAusencia,
    PedidoDeCambioDeGrupo,
    PedidoDeCierreFinal,
    PedidoDeMaterial,
    PedidoDeOral,
    PedidoDeSumar,
    PedidoSobreGrupo,
)
from tests.unit.trabajos_practicos._fakes import AHORA, RelojFijo
from tests.unit.trabajos_practicos.use_cases.test_cerrar_entrega import ConCierres
from tests.unit.trabajos_practicos.use_cases.test_grupos import ANA, BRUNO, CARLA

pytestmark = pytest.mark.historia("US-14.3.1")


class ConFinales(ConCierres):
    """Ana y Carla en el grupo que evalúan los dos docentes; Bruno, en otro."""

    async def preparar(self):
        await super().preparar()
        await SumarEstudiantesUseCase(self.servicio, self.guarda).execute(
            PedidoDeSumar(self.docente, self.grupo.id, [CARLA])
        )
        self.abrir_final = FinalesService(self.servicio, self.evaluaciones, self.finales)
        return self

    def _sobre(self, docente, grupo=None):
        return docente or self.docente, grupo or self.grupo.id

    async def material(self, valor="superado", docente=None, grupo=None):
        pedido = PedidoDeMaterial(*self._sobre(docente, grupo), valor)
        await EvaluarMaterialUseCase(self.abrir_final).execute(pedido)

    async def oral(self, nota=8, estudiante=ANA, docente=None, grupo=None):
        pedido = PedidoDeOral(*self._sobre(docente, grupo), estudiante, nota)
        await PonerOralUseCase(self.abrir_final).execute(pedido)

    async def ausencia(self, estudiante=ANA, ausente=True, docente=None):
        pedido = PedidoDeAusencia(*self._sobre(docente), estudiante, ausente)
        await MarcarAusenciaUseCase(self.abrir_final).execute(pedido)

    async def cerrar_final(self, notas, docente=None):
        pedido = PedidoDeCierreFinal(*self._sobre(docente), notas)
        await CerrarFinalUseCase(self.abrir_final).execute(pedido)

    async def reabrir_final(self, docente=None):
        pedido = PedidoSobreGrupo(*self._sobre(docente))
        await ReabrirFinalUseCase(self.abrir_final).execute(pedido)

    async def ver_final(self, docente=None, grupo=None):
        revision = await ConsultarFinalUseCase(
            self.abrir_final, self.finales, self.participantes
        ).execute(PedidoSobreGrupo(*self._sobre(docente, grupo)))
        return presentar_final(revision)

    async def de(self, estudiante, docente=None):
        vista = await self.ver_final(docente)
        return next(e for e in vista.estudiantes if e.id == estudiante)

    async def todo_cargado(self):
        """Entrega 7, material 10 y oral 8: 4,90 + 1,60 + 1,00 = 7,50 → 8."""
        await self.confirmar()
        await self.cerrar()
        await self.material()
        await self.oral()
        await self.oral(estudiante=CARLA)

    async def con_final_cerrada(self):
        await self.todo_cargado()
        await self.cerrar_final({ANA: 8, CARLA: 8})


@pytest.fixture
async def e():
    return await ConFinales().preparar()


async def test_falta_todo_y_se_dice_que(e):
    ana = await e.de(ANA)

    assert ana.falta == ["cerrar «Propuesta»", "el oral", "el material"]
    assert (ana.nota, ana.nota_oculta) == (None, False)
    assert (await e.ver_final()).estado == "con_pendientes"


async def test_con_todo_cargado_muestra_la_nota_y_el_calculo(e):
    await e.todo_cargado()

    ana = await e.de(ANA)
    assert (ana.nota.valor, ana.nota.nivel, ana.falta) == (8, "alcanzado", [])
    calculo = ana.nota.calculo
    partes = [calculo.entregas, calculo.oral, calculo.material, calculo.total]
    assert list(map(str, partes)) == ["4.90", "1.60", "1.00", "7.50"]
    assert (await e.ver_final()).estado == "lista_para_cerrar"


async def test_cargar_no_hace_esperar_a_otros_y_cerrar_si(e):
    await e.todo_cargado()
    e.repo.bloqueados.clear()

    await e.oral(9)
    assert e.repo.bloqueados == []
    await e.cerrar_final({ANA: 8, CARLA: 8})

    assert e.repo.bloqueados == [e.trabajo.id]
    assert e.finales.bloqueadas[-1] == e.grupo.id


async def test_solo_los_docentes_del_grupo_y_sobre_sus_integrantes(e):
    ajeno = uuid4()
    for cambio in (e.material(grupo=e.ajeno.id), e.oral(estudiante=BRUNO, grupo=e.ajeno.id)):
        with pytest.raises(NoEvaluaAlGrupo):
            await cambio
    with pytest.raises(NoEvaluaAlGrupo):
        pedido = PedidoDeCierreFinal(e.docente, e.ajeno.id, {})
        await CerrarFinalUseCase(e.abrir_final).execute(pedido)
    for cambio in (e.oral(estudiante=BRUNO), e.ausencia(BRUNO)):
        with pytest.raises(EstudianteNoIntegra):
            await cambio
    with pytest.raises(DocenteNoEsDeLaComision):
        e.comisiones.agregar(e.materia, ajeno)
        await e.ver_final(ajeno)
    assert e.finales.bloqueadas.count(e.ajeno.id) == 0


async def test_con_la_comision_cerrada_se_consulta_y_no_se_cambia(e):
    await e.todo_cargado()
    e.comisiones.cerrar(e.comision)

    assert (await e.de(ANA)).nota.valor == 8
    for cambio in (e.material("alcanzado"), e.oral(3), e.ausencia(), e.cerrar_final({})):
        with pytest.raises(ComisionNoAdmiteCambios):
            await cambio


async def test_el_oral_ajeno_y_la_nota_se_ven_despues_de_poner_el_propio(e):
    await e.todo_cargado()

    de_otra = await e.de(ANA, e.otra)
    assert [(o.nombre, o.nota) for o in de_otra.otros_orales] == [("Yo", None)]
    assert (de_otra.nota, de_otra.nota_oculta, de_otra.mi_oral) == (None, True, None)
    historial = (await e.ver_final(e.otra)).historial
    assert [c.hecho for c in historial] == ["material_evaluado"]

    await e.oral(6, docente=e.otra)

    de_otra = await e.de(ANA, e.otra)
    assert [o.nota for o in de_otra.otros_orales] == [8]
    assert str(de_otra.nota.calculo.oral) == "1.40"
    assert (await e.de(CARLA, e.otra)).nota is None
    historial = (await e.ver_final(e.otra)).historial
    assert {c.estudiante for c in historial} == {None, "Ana"}


async def test_quien_no_evalua_al_grupo_la_ve_recien_al_cierre(e):
    mirona = uuid4()
    e.comisiones.asignados.add((mirona, e.comision))
    e.participantes.por_comision[e.comision].docentes[mirona] = "Mirona"
    await e.todo_cargado()

    vista = await e.ver_final(mirona)
    assert not vista.me_toca and all(x.nota is None for x in vista.estudiantes)
    await e.cerrar_final({ANA: 8, CARLA: 8})

    vista = await e.ver_final(mirona)
    assert [x.nota.valor for x in vista.estudiantes] == [8, 8]
    assert [o.nota for o in vista.estudiantes[0].otros_orales] == [8]
    assert vista.cerrada_por == "Yo"


async def test_ausente_tiene_4_y_al_quitarlo_vuelve_su_calculo(e):
    await e.todo_cargado()
    await e.ausencia()

    ana = await e.de(ANA, e.otra)
    assert (ana.ausente, ana.nota.valor, ana.nota.calculo) == (True, 4, None)
    assert [o.nota for o in ana.otros_orales] == [None]
    await e.ausencia(ausente=False)

    assert (await e.de(ANA)).nota.valor == 8


async def test_con_alguien_pendiente_no_se_cierra_y_dice_que_falta(e):
    await e.material()
    await e.ausencia(ANA)

    with pytest.raises(NotasPendientes) as error:
        await e.cerrar_final({ANA: 4})

    assert error.value.detalle()["pendientes"] == [
        {"estudiante": "Carla", "falta": ["cerrar «Propuesta»", "el oral"]}
    ]


async def test_cierra_si_las_notas_son_las_que_se_vieron(e):
    await e.todo_cargado()
    await e.oral(3, docente=e.otra)

    with pytest.raises(NotaCambiada):
        await e.cerrar_final({ANA: 8, CARLA: 8})
    with pytest.raises(NotaCambiada):
        await e.cerrar_final({ANA: 7})
    await e.cerrar_final({ANA: 7, CARLA: 8})

    guardada = e.finales.finales[e.grupo.id]
    assert {q: guardada.de(q).nota for q in (ANA, CARLA)} == {ANA: 7, CARLA: 8}
    assert e.finales.renglones[e.grupo.id][-1].firma == Firma(e.docente, AHORA)


async def test_quien_no_ve_una_nota_cierra_sin_ella(e):
    """La pantalla le dice que la va a ver al cerrar: no puede mandar lo que no vio."""
    await e.todo_cargado()
    await e.oral(8, docente=e.otra)

    with pytest.raises(NotaCambiada):
        await e.cerrar_final({ANA: 8, CARLA: 8}, docente=e.otra)
    await e.cerrar_final({ANA: 8}, docente=e.otra)

    assert (await e.de(CARLA, e.otra)).nota.valor == 8


async def test_cerrada_no_cambia_hasta_reabrirla(e):
    await e.con_final_cerrada()

    for cambio in (e.material("alcanzado"), e.oral(3), e.ausencia(), e.cerrar_final({})):
        with pytest.raises(NotaFinalCerrada):
            await cambio
    await e.reabrir_final(e.otra)
    assert (await e.ver_final()).estado == "reabierta"
    await e.oral(10)
    await e.cerrar_final({ANA: 8, CARLA: 8})

    assert (await e.ver_final()).estado == "cerrada"


async def test_el_tablero_dice_como_va_cada_grupo(e):
    await e.todo_cargado()

    tablero = await ConsultarTableroFinalUseCase(e.abrir_final).execute(
        e.en(e.trabajo.id, e.comision)
    )

    vistos = [
        (g.nombre, g.me_toca, g.estado, g.pendientes) for g in presentar_tablero_final(tablero)
    ]
    assert vistos == [
        ("Grupo 1", True, "lista_para_cerrar", 0),
        ("Grupo 2", False, "con_pendientes", 1),
    ]


class TestConUnaNotaFinalCerrada:
    """INV-TP-19 e INV-TP-20."""

    async def test_no_cambian_los_pesos_ni_las_entregas(self, e):
        await e.con_final_cerrada()
        cambiar = CambiarTrabajoPracticoUseCase(e.repo, e.permisos, e.guarda)
        sobre = e.sobre(e.trabajo.id)

        with pytest.raises(NotaFinalCerrada, match=r"Grupo 1 \(Comisión 1\)"):
            await cambiar.execute(sobre, None, (60, 30, 10))
        with pytest.raises(NotaFinalCerrada):
            await AgregarEntregaUseCase(e.repo, e.permisos, e.guarda).execute(
                e.entrega(e.trabajo.id)
            )
        anular = AnularEntregaUseCase(e.repo, e.permisos, e.guarda, RelojFijo())
        with pytest.raises(NotaFinalCerrada, match="Grupo 1"):
            await anular.execute(e.en(e.trabajo.id, e.comision), e.entrega_id)
        cambiado = await cambiar.execute(sobre, "Otro nombre", (70, 20, 10))
        assert cambiado.nombre == "Otro nombre"

    async def test_en_otra_comision_si_se_anula(self, e):
        await e.con_final_cerrada()
        otra = e.comisiones.agregar(e.materia, e.docente)
        trabajo = e.repo.trabajos[e.trabajo.id]
        trabajo.aplicar_a(otra)

        await AnularEntregaUseCase(e.repo, e.permisos, e.guarda, RelojFijo()).execute(
            e.en(e.trabajo.id, otra), e.entrega_id
        )

        assert e.repo.trabajos[e.trabajo.id].vigentes_en(otra) == []

    async def test_no_se_entra_ni_se_sale_de_ese_grupo(self, e):
        await e.con_final_cerrada()
        cambiar = CambiarDeGrupoUseCase(e.servicio, e.finales, e.guarda)
        e.grupos.grupos[e.ajeno.id].integrantes.add(uuid4())

        with pytest.raises(NotaFinalCerrada):
            await cambiar.execute(PedidoDeCambioDeGrupo(e.docente, e.grupo.id, ANA, e.ajeno.id))
        sueltas = e.participantes.por_comision[e.comision].estudiantes
        sueltas[uuid4()] = "Dora"
        e.grupos.evaluaciones_confirmadas = False
        with pytest.raises(NotaFinalCerrada):
            await SumarEstudiantesUseCase(e.servicio, e.guarda).execute(
                PedidoDeSumar(e.docente, e.grupo.id, [next(reversed(sueltas))])
            )
        assert e.grupos.grupos[e.grupo.id].integrantes == {ANA, CARLA}

    async def test_no_se_reabre_la_entrega_que_le_cuenta_a_un_integrante(self, e):
        await e.todo_cargado()
        e.grupos.grupos[e.grupo.id].integrantes.discard(CARLA)
        e.grupos.grupos[e.ajeno.id].integrantes.add(CARLA)
        e.finales.finales[e.ajeno.id] = cerrada(e.ajeno.id)

        with pytest.raises(NotaFinalCerrada, match="Grupo 2"):
            await e.reabrir()
        e.finales.finales.clear()
        await e.reabrir()

        assert e.guardada().estado == "reabierta"


async def test_quien_cambia_de_grupo_lleva_su_oral(e):
    await e.todo_cargado()

    await CambiarDeGrupoUseCase(e.servicio, e.finales, e.guarda).execute(
        PedidoDeCambioDeGrupo(e.docente, e.grupo.id, CARLA, e.ajeno.id)
    )

    assert e.finales.finales[e.ajeno.id].de(CARLA).orales == {e.docente: 8}
    assert CARLA not in e.finales.finales[e.grupo.id].por_estudiante
    carla = (await e.ver_final(grupo=e.ajeno.id)).estudiantes[1]
    assert carla.falta == ["el material"]


def cerrada(grupo_id):
    final = EvaluacionFinal(grupo_id, por_estudiante={CARLA: FinalDeEstudiante(ausente=True)})
    final.cerrar({CARLA: 4}, Firma(uuid4(), AHORA))
    return final
