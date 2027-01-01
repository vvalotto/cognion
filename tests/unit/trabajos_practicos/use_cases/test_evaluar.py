"""Casos de uso de la evaluación: permisos, bloqueos y qué se guarda; y lo que muestran."""

from dataclasses import asdict
from uuid import uuid4

import pytest

from src.trabajos_practicos.entities.errors import (
    ComisionNoAdmiteCambios,
    EntregaNoExiste,
    EvaluacionEmpezada,
    GrupoNoExiste,
    NoEvaluaAlGrupo,
    RubricaCambiada,
)
from src.trabajos_practicos.entities.evaluacion_de_entrega import HechoDeEvaluacion
from src.trabajos_practicos.entities.grupo import Firma
from src.trabajos_practicos.interface_adapters.presenters.evaluacion_presenter import (
    presentar_evaluacion,
)
from src.trabajos_practicos.interface_adapters.presenters.tablero_presenter import (
    presentar_tablero,
)
from src.trabajos_practicos.use_cases.consultar_tablero import ConsultarTableroUseCase
from src.trabajos_practicos.use_cases.evaluaciones_service import EvaluacionesService
from src.trabajos_practicos.use_cases.evaluar import (
    AnotarObservacionUseCase,
    ConfirmarEvaluacionUseCase,
    ConsultarEvaluacionUseCase,
    MarcarCriterioUseCase,
)
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoDeDocentes,
    PedidoDeEvaluacion,
    PedidoDeMarca,
    PedidoDeObservacion,
    PedidoEnComision,
)
from src.trabajos_practicos.use_cases.repartir_grupos import AsignarDocentesUseCase
from tests.unit.trabajos_practicos._fakes import AHORA, FakeEvaluaciones
from tests.unit.trabajos_practicos.use_cases.test_grupos import ANA, BRUNO, ConGrupos

pytestmark = pytest.mark.historia("US-14.2.1")


class ConEvaluaciones(ConGrupos):
    """Un grupo que evalúan dos docentes, y otro que no evalúa nadie."""

    async def preparar(self):
        await super().preparar()
        self.otra = uuid4()
        self.comisiones.asignados.add((self.otra, self.comision))
        self.participantes.por_comision[self.comision].docentes[self.otra] = "Otra"
        self.grupo, self.ajeno = await self.armar(ANA), await self.armar(BRUNO)
        await AsignarDocentesUseCase(self.servicio).execute(
            PedidoDeDocentes(self.docente, self.grupo.id, [self.docente, self.otra])
        )
        self.criterios = [c.id for c in self.trabajo.entregas[0].criterios]
        self.evaluaciones = FakeEvaluaciones()
        self.abrir = EvaluacionesService(self.servicio, self.evaluaciones)
        self.repo.bloqueados.clear()
        return self

    def _clave(self, docente, grupo):
        return docente or self.docente, grupo or self.grupo.id, self.entrega_id

    async def marcar(self, criterio=None, valor="alcanzado", docente=None, grupo=None):
        pedido = PedidoDeMarca(*self._clave(docente, grupo), criterio or self.criterios[0], valor)
        return await MarcarCriterioUseCase(self.abrir).execute(pedido)

    async def anotar(self, texto, docente=None):
        pedido = PedidoDeObservacion(*self._clave(docente, None), texto)
        return await AnotarObservacionUseCase(self.abrir).execute(pedido)

    async def confirmar(self, docente=None):
        for criterio in self.criterios:
            await self.marcar(criterio, docente=docente)
        pedido = PedidoDeEvaluacion(*self._clave(docente, None))
        return await ConfirmarEvaluacionUseCase(self.abrir, self.repo).execute(pedido)

    async def ver(self, docente=None, grupo=None):
        pedido = PedidoDeEvaluacion(*self._clave(docente, grupo))
        return await ConsultarEvaluacionUseCase(self.abrir).execute(pedido)

    async def tablero(self, entrega_id=None):
        pedido = PedidoEnComision(self.docente, self.trabajo.id, self.comision)
        return await ConsultarTableroUseCase(self.servicio, self.evaluaciones).execute(
            pedido, entrega_id or self.entrega_id
        )


@pytest.fixture
async def e():
    return await ConEvaluaciones().preparar()


async def test_marcar_guarda_y_no_hace_esperar_a_otros_docentes(e):
    await e.marcar(valor="superado")
    await e.anotar("Bien")

    vista = presentar_evaluacion(await e.ver())
    assert vista.criterios[0].valor == "superado"
    assert vista.observacion == "Bien"
    assert e.repo.bloqueados == [] and len(e.repo.compartidos) == 2
    assert e.evaluaciones.bloqueadas == [(e.grupo.id, e.entrega_id)] * 2


async def test_confirmar_bloquea_el_trabajo_y_guarda_la_rubrica_fija(e):
    await e.confirmar()

    assert e.repo.bloqueados == [e.trabajo.id]
    assert e.repo.trabajos[e.trabajo.id].entregas[0].rubrica_fija
    [renglon] = e.evaluaciones.historial
    assert renglon.hecho == HechoDeEvaluacion.EVALUACION_CONFIRMADA
    assert renglon.firma == Firma(e.docente, AHORA)


async def test_la_segunda_confirmacion_no_vuelve_a_guardar_el_trabajo(e, monkeypatch):
    await e.confirmar()

    async def no_se_llama(trabajo):
        raise AssertionError

    monkeypatch.setattr(e.repo, "guardar", no_se_llama)
    await e.confirmar(e.otra)

    assert (await e.ver()).evaluacion.confirmaron() == {e.docente, e.otra}


async def test_lo_que_se_rechaza_no_bloquea_la_evaluacion(e):
    with pytest.raises(NoEvaluaAlGrupo):
        await e.marcar(grupo=e.ajeno.id)
    with pytest.raises(NoEvaluaAlGrupo):
        await e.ver(grupo=e.ajeno.id)
    with pytest.raises(GrupoNoExiste):
        await e.marcar(grupo=uuid4())
    e.comisiones.cerrar(e.comision)
    with pytest.raises(ComisionNoAdmiteCambios):
        await e.marcar()

    assert e.evaluaciones.bloqueadas == []
    assert (await e.ver()).mia.valores == {}


async def test_un_criterio_que_ya_no_esta_no_se_guarda(e):
    with pytest.raises(RubricaCambiada):
        await e.marcar(uuid4())

    assert e.evaluaciones.evaluaciones == {}


async def test_con_evaluaciones_confirmadas_no_se_arman_grupos(e):
    e.grupos.evaluaciones_confirmadas = True

    with pytest.raises(EvaluacionEmpezada):
        await e.armar(uuid4())


async def test_la_evaluacion_no_muestra_lo_de_los_demas(e):
    await e.anotar("Secreto", docente=e.otra)
    await e.confirmar(e.otra)

    vista = presentar_evaluacion(await e.ver())

    [otra] = vista.otros_docentes
    assert (otra.nombre, otra.confirmo) == ("Otra", True)
    assert all(c.valor is None for c in vista.criterios)
    assert "Secreto" not in str(asdict(vista)) and "alcanzado" not in str(asdict(vista))
    assert vista.grupo_nombre == "Grupo 1"
    assert [p.nombre for p in vista.integrantes] == ["Ana"]


async def test_el_tablero(e):
    await e.confirmar()

    uno, dos = presentar_tablero(await e.tablero()).grupos

    assert (uno.nombre, uno.me_toca, uno.estado) == ("Grupo 1", True, "falta_otro_docente")
    assert uno.criterios_marcados == len(e.criterios)
    assert {d.nombre: d.confirmo for d in uno.docentes} == {"Yo": True, "Otra": False}
    assert (dos.nombre, dos.me_toca, dos.estado) == ("Grupo 2", False, "sin_evaluar")
    with pytest.raises(EntregaNoExiste):
        await e.tablero(uuid4())
