"""Revisar, cerrar y reabrir: permisos, qué se guarda y qué ve cada uno (`RF-31`)."""

import inspect
from decimal import Decimal

import pytest

from src.trabajos_practicos.entities.errors import (
    EntregaCerrada,
    EntregaNoCerrada,
    EntregaYaAnulada,
    FaltaTuEvaluacion,
    NoEvaluaAlGrupo,
    NotaCambiada,
)
from src.trabajos_practicos.entities.grupo import Firma
from src.trabajos_practicos.entities.historial_de_evaluacion import (
    HechoDeEvaluacion,
)
from src.trabajos_practicos.interface_adapters.presenters.revision_presenter import (
    presentar_revision,
)
from src.trabajos_practicos.interface_adapters.presenters.tablero_presenter import (
    presentar_tablero,
)
from src.trabajos_practicos.use_cases import cerrar_entrega, evaluar
from src.trabajos_practicos.use_cases.cerrar_entrega import (
    CerrarEntregaUseCase,
    ConsultarRevisionUseCase,
    ReabrirEntregaUseCase,
)
from src.trabajos_practicos.use_cases.evaluar import (
    AnotarObservacionUseCase,
    ConfirmarEvaluacionUseCase,
    MarcarCriterioUseCase,
)
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoDeCierre,
    PedidoDeDocentes,
    PedidoDeEvaluacion,
    PedidoSobreGrupo,
)
from src.trabajos_practicos.use_cases.repartir_grupos import (
    AsignarDocentesUseCase,
    QuitarCambioDeDocentesUseCase,
)
from tests.unit.trabajos_practicos._fakes import AHORA
from tests.unit.trabajos_practicos.use_cases.test_evaluar import ConEvaluaciones

pytestmark = pytest.mark.historia("US-14.2.2")


class ConCierres(ConEvaluaciones):
    """Agrega revisar, cerrar y reabrir el grupo que evalúan los dos docentes."""

    async def cerrar(self, nota="7.00", docente=None, grupo=None):
        pedido = PedidoDeCierre(*self._clave(docente, grupo), nota)
        await CerrarEntregaUseCase(self.abrir).execute(pedido)

    async def reabrir(self, docente=None):
        pedido = PedidoDeEvaluacion(*self._clave(docente, None))
        await ReabrirEntregaUseCase(self.abrir, self.evaluaciones, self.guarda).execute(pedido)

    async def revisar(self, docente=None, grupo=None):
        revision = await ConsultarRevisionUseCase(
            self.abrir, self.evaluaciones, self.participantes
        ).execute(PedidoDeEvaluacion(*self._clave(docente, grupo)))
        return presentar_revision(revision)

    def guardada(self):
        return self.evaluaciones.evaluaciones[self.grupo.id, self.entrega_id]

    def historial(self):
        return self.evaluaciones.renglones[self.grupo.id, self.entrega_id]


@pytest.fixture
async def e():
    return await ConCierres().preparar()


async def test_cerrar_registra_integrantes_docentes_y_nota(e):
    await e.confirmar()

    await e.cerrar()

    assert e.guardada().cierre.integrantes == e.grupo.integrantes
    assert e.guardada().cierre.docentes == {e.docente}
    ultimo = e.historial()[-1]
    assert (ultimo.hecho, ultimo.firma) == (
        HechoDeEvaluacion.ENTREGA_CERRADA,
        Firma(e.docente, AHORA),
    )
    assert ultimo.nota == Decimal("7.00")


async def test_no_cierra_quien_no_confirmo_ni_quien_no_lo_evalua(e):
    await e.confirmar(e.otra)

    with pytest.raises(FaltaTuEvaluacion):
        await e.cerrar()
    with pytest.raises(NoEvaluaAlGrupo):
        await e.cerrar(grupo=e.ajeno.id)
    with pytest.raises(EntregaNoCerrada):
        await e.reabrir()


async def test_si_la_nota_cambio_no_se_cierra(e):
    await e.confirmar()
    await e.confirmar(e.otra)
    for criterio in e.criterios:
        await e.marcar(criterio, "superado", docente=e.otra)

    with pytest.raises(NotaCambiada):
        await e.cerrar("7.00")
    await e.cerrar("8.50")

    assert (await e.revisar()).notas.nota.nivel == "superado"


async def test_cerrada_nadie_la_cambia(e):
    await e.confirmar()
    await e.cerrar()
    antes = e.guardada()

    for cambio in (
        e.marcar(valor="superado"),
        e.anotar("Otra cosa"),
        e.confirmar(e.otra),
        e.cerrar(),
        AsignarDocentesUseCase(e.servicio, e.evaluaciones).execute(
            PedidoDeDocentes(e.docente, e.grupo.id, [e.docente], e.entrega_id)
        ),
        QuitarCambioDeDocentesUseCase(e.servicio, e.evaluaciones).execute(
            PedidoSobreGrupo(e.docente, e.grupo.id), e.entrega_id
        ),
    ):
        with pytest.raises(EntregaCerrada):
            await cambio
    assert e.guardada() == antes


async def test_cambiar_a_los_docentes_del_grupo_no_cambia_una_cerrada(e):
    await e.confirmar()
    await e.cerrar()

    await AsignarDocentesUseCase(e.servicio, e.evaluaciones).execute(
        PedidoDeDocentes(e.docente, e.grupo.id, [e.otra])
    )

    vista = await e.revisar()
    assert vista.notas.nota.valor == Decimal("7.00")
    assert [d.nombre for d in vista.notas.docentes] == ["Yo"]
    assert not vista.me_toca


async def test_sin_cerrar_quien_ya_no_evalua_no_cuenta(e):
    await e.confirmar()
    for criterio in e.criterios:
        await e.marcar(criterio, "superado", docente=e.otra)
    await ConfirmarEvaluacionUseCase(e.abrir, e.repo).execute(
        PedidoDeEvaluacion(*e._clave(e.otra, None))
    )
    assert (await e.revisar()).notas.nota.valor == Decimal("8.50")

    await AsignarDocentesUseCase(e.servicio, e.evaluaciones).execute(
        PedidoDeDocentes(e.docente, e.grupo.id, [e.docente])
    )

    assert (await e.revisar()).notas.nota.valor == Decimal("7.00")


async def test_con_la_entrega_anulada_no_se_cierra(e):
    await e.confirmar()
    trabajo = e.repo.trabajos[e.trabajo.id]
    trabajo.anular_entrega(e.entrega_id, e.comision, e.docente, AHORA)

    with pytest.raises(EntregaYaAnulada):
        await e.cerrar()


async def test_antes_del_cierre_solo_ve_las_notas_quien_confirmo(e):
    await e.confirmar(e.otra)

    sin_confirmar, ajena = await e.revisar(), await e.revisar(docente=None, grupo=e.ajeno.id)
    assert sin_confirmar.notas is None and sin_confirmar.me_toca
    assert {d.nombre: d.confirmo for d in sin_confirmar.docentes} == {"Otra": True, "Yo": False}
    assert ajena.notas is None and not ajena.me_toca
    assert (await e.revisar(e.otra)).notas is not None

    await e.cerrar(docente=e.otra)

    vista = await e.revisar()
    assert vista.notas is not None
    assert (vista.estado, vista.cerrada_por) == ("cerrada", "Otra")


async def test_reabierta_la_ve_de_nuevo_solo_quien_confirmo(e):
    await e.confirmar(e.otra)
    await e.cerrar(docente=e.otra)

    await e.reabrir()

    assert (await e.revisar()).notas is None
    assert (await e.revisar(e.otra)).estado == "reabierta"
    await e.marcar(valor="superado", docente=e.otra)


async def test_la_revision_dice_de_donde_sale_la_nota(e):
    await e.anotar("Muy bien", docente=e.otra)
    await e.confirmar(e.otra)
    await e.confirmar()
    await e.marcar(valor="superado")

    vista = (await e.revisar()).notas

    primero = vista.criterios[0]
    assert {v.docente_id: v.valor for v in primero.valores} == {
        e.otra: "alcanzado",
        e.docente: "superado",
    }
    assert (primero.nota.valor, primero.nota.nivel) == (Decimal("8.50"), "superado")
    assert [(d.nombre, d.observacion) for d in vista.docentes] == [("Otra", "Muy bien"), ("Yo", "")]
    cambio = vista.historial[-1]
    assert (cambio.criterio, cambio.anterior, cambio.nuevo) == (
        primero.texto,
        "alcanzado",
        "superado",
    )


async def test_nombra_a_quienes_ya_no_estan_en_la_comision(e):
    await e.confirmar(e.otra)
    await e.cerrar(docente=e.otra)
    personas = e.participantes.por_comision[e.comision]
    for quien in (personas.docentes, personas.estudiantes):
        for cuenta in [c for c in quien if c == e.otra or c in e.grupo.integrantes]:
            e.participantes.ya_no_estan[cuenta] = quien.pop(cuenta)

    vista = await e.revisar()

    assert vista.cerrada_por == "Otra"
    assert [p.nombre for p in vista.integrantes] == ["Ana"]
    assert [d.nombre for d in vista.notas.docentes] == ["Otra"]
    assert vista.docentes[0].nombre == "Yo"


async def test_el_tablero_con_cerradas_y_reabiertas(e):
    await e.confirmar(e.otra)
    assert presentar_tablero(await e.tablero()).grupos[0].nota is None
    await e.cerrar(docente=e.otra)

    cerrado = presentar_tablero(await e.tablero()).grupos[0]
    assert (cerrado.estado, cerrado.nota.valor) == ("cerrada", Decimal("7.00"))
    assert not cerrado.confirme

    await e.reabrir()
    reabierto = presentar_tablero(await e.tablero()).grupos[0]
    assert (reabierto.estado, reabierto.nota) == ("reabierta", None)


CAMBIOS = {
    ConfirmarEvaluacionUseCase: (lambda e: e.confirmar(), "evaluacion_confirmada"),
    MarcarCriterioUseCase: (lambda e: e.marcar(valor="superado"), "criterio_corregido"),
    AnotarObservacionUseCase: (lambda e: e.anotar("Otra"), "observacion_corregida"),
    CerrarEntregaUseCase: (lambda e: e.cerrar("10.00"), "entrega_cerrada"),
    ReabrirEntregaUseCase: (lambda e: e.reabrir(), "entrega_reabierta"),
}


async def test_todo_lo_que_cambia_una_evaluacion_confirmada_queda_en_el_historial(e):
    """`ADR-044`: un caso de uso nuevo que modifique una evaluación tiene que sumarse acá."""
    modifican = {
        clase
        for modulo in (evaluar, cerrar_entrega)
        for nombre, clase in inspect.getmembers(modulo, inspect.isclass)
        if nombre.endswith("UseCase") and not nombre.startswith("Consultar")
    }
    assert modifican == CAMBIOS.keys()

    for cambiar, hecho in CAMBIOS.values():
        antes = len(e.evaluaciones.renglones.get((e.grupo.id, e.entrega_id), []))
        await cambiar(e)
        [nuevo] = e.historial()[antes:]
        assert (nuevo.hecho, nuevo.firma) == (hecho, Firma(e.docente, AHORA))
        assert nuevo.nota is not None
