"""`EliminarActividadUseCase`: persistencia, rechazos, autorización y aviso."""

from datetime import timedelta
from uuid import uuid4

import pytest

from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
)
from src.actividad_evaluativa.entities.errors import (
    ActividadConEvaluaciones,
    ActividadNoExiste,
    MateriaNoAutorizada,
)
from src.actividad_evaluativa.entities.eventos_registro import para_almacenar
from src.actividad_evaluativa.entities.ports.actividad_query_port import (
    ActividadQueryPort,
    ActividadResumen,
)
from src.actividad_evaluativa.entities.ports.materia_consulta_port import MateriaDTO
from src.actividad_evaluativa.use_cases.eliminar_actividad import (
    AGGREGATE_TYPE,
    EliminarActividadUseCase,
)
from src.actividad_evaluativa.use_cases.verificar_autorizacion_comision import (
    VerificarAutorizacionComisionService,
)
from tests._reloj import RelojDePrueba
from tests.unit.inc3._fakes import (
    DOCENTE_DE_PRUEBA,
    FakeComisionConsultaPort,
    FakeEventStore,
    FakeMateriaConsultaPort,
    FakeNotificacionPort,
)

pytestmark = pytest.mark.historia("US-MF-02")


class _ConEvaluaciones(ActividadQueryPort):
    """Devuelve la cantidad de evaluaciones que se le indique."""

    def __init__(self) -> None:
        self.activas = 0
        self.finalizadas = 0

    async def listar_por_materia(self, materia_id):
        return []

    async def obtener(self, actividad_id):
        ahora = RelojDePrueba().ahora()
        return ActividadResumen(
            actividad_id, uuid4(), "", ahora, ahora, 5, 1, False, self.activas, self.finalizadas
        )


class _Escenario:
    def __init__(self) -> None:
        self.event_store = FakeEventStore()
        self.consulta = _ConEvaluaciones()
        self.materias = FakeMateriaConsultaPort()
        self.notificacion = FakeNotificacionPort()
        self.comisiones = FakeComisionConsultaPort()
        self.reloj = RelojDePrueba()
        self.materia_id = uuid4()
        self.materias.materias[self.materia_id] = MateriaDTO(self.materia_id, "Ingeniería")
        self.use_case = EliminarActividadUseCase(
            self.event_store,
            self.consulta,
            self.materias,
            self.notificacion,
            VerificarAutorizacionComisionService(self.comisiones),
            self.reloj,
        )

    async def actividad(self, vence_en_dias: int = 1):
        ahora = self.reloj.ahora()
        actividad, creada = ActividadEvaluativaPeriodoAbierto.crear(
            self.materia_id,
            ahora - timedelta(days=2),
            ahora + timedelta(days=vence_en_dias),
            5,
            1,
            "Parcial",
            comisiones_ids=frozenset({uuid4()}),
            ahora=ahora,
        )
        await self.event_store.append(AGGREGATE_TYPE, actividad.id, 0, [para_almacenar(creada)])
        return actividad

    async def tipos(self, actividad_id):
        return [e.event_type for e in await self.event_store.load(AGGREGATE_TYPE, actividad_id)]


async def test_agrega_el_evento_sin_avisar():
    escenario = _Escenario()
    actividad = await escenario.actividad()

    await escenario.use_case.execute(
        actividad.id, avisar_estudiantes=False, docente_id=DOCENTE_DE_PRUEBA
    )

    assert (await escenario.tipos(actividad.id))[-1] == "ActividadEvaluativaEliminada"
    assert escenario.notificacion.eliminaciones == []


async def test_avisa_si_se_pide():
    escenario = _Escenario()
    actividad = await escenario.actividad()

    await escenario.use_case.execute(
        actividad.id, avisar_estudiantes=True, docente_id=DOCENTE_DE_PRUEBA
    )

    [aviso] = escenario.notificacion.eliminaciones
    assert (aviso["materia_nombre"], aviso["titulo"]) == ("Ingeniería", "Parcial")


async def test_una_vencida_no_avisa_aunque_se_pida():
    escenario = _Escenario()
    actividad = await escenario.actividad(vence_en_dias=-1)

    await escenario.use_case.execute(
        actividad.id, avisar_estudiantes=True, docente_id=DOCENTE_DE_PRUEBA
    )

    assert escenario.notificacion.eliminaciones == []


@pytest.mark.parametrize(("activas", "finalizadas"), [(1, 0), (0, 1)])
async def test_con_evaluaciones_no_guarda_nada(activas, finalizadas):
    escenario = _Escenario()
    escenario.consulta.activas, escenario.consulta.finalizadas = activas, finalizadas
    actividad = await escenario.actividad()

    with pytest.raises(ActividadConEvaluaciones):
        await escenario.use_case.execute(
            actividad.id, avisar_estudiantes=True, docente_id=DOCENTE_DE_PRUEBA
        )

    assert len(await escenario.tipos(actividad.id)) == 1
    assert escenario.notificacion.eliminaciones == []


async def test_inexistente_y_ya_eliminada():
    escenario = _Escenario()
    actividad = await escenario.actividad()
    await escenario.use_case.execute(
        actividad.id, avisar_estudiantes=False, docente_id=DOCENTE_DE_PRUEBA
    )

    for actividad_id in (uuid4(), actividad.id):
        with pytest.raises(ActividadNoExiste):
            await escenario.use_case.execute(
                actividad_id, avisar_estudiantes=False, docente_id=DOCENTE_DE_PRUEBA
            )


async def test_un_docente_sin_la_materia_no_elimina():
    escenario = _Escenario()
    actividad = await escenario.actividad()

    with pytest.raises(MateriaNoAutorizada):
        await escenario.use_case.execute(actividad.id, False, docente_id=uuid4())

    assert len(await escenario.tipos(actividad.id)) == 1
