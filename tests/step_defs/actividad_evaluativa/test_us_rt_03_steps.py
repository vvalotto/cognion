"""Steps BDD de `US-RT-03`: el cierre no queda a medias y la nota final cuenta lo terminado (`@backend`).

Los escenarios de concurrencia y de reintento (A y B) corren los casos de uso con los fakes en memoria
porque necesitan forzar un choque o dejar una evaluación a medias; el resto va por la API y la base.
"""

from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from pytest_bdd import given, scenario, then, when
from sqlalchemy import text

from src.actividad_evaluativa.entities.errors import FueraDePeriodo
from src.actividad_evaluativa.entities.evaluacion import Evaluacion
from src.actividad_evaluativa.entities.eventos import ActividadEvaluativaCreada
from src.actividad_evaluativa.entities.eventos_registro import para_almacenar
from src.actividad_evaluativa.entities.ports.event_store_port import EventoParaAlmacenar
from src.actividad_evaluativa.frameworks.event_store.sqlalchemy_event_store import (
    SQLAlchemyEventStore,
)
from src.actividad_evaluativa.use_cases.cerrar_actividad import AGGREGATE_TYPE
from src.actividad_evaluativa.use_cases.finalizar_evaluacion import AGGREGATE_TYPE_EVALUACION
from src.actividad_evaluativa.use_cases.reanudar_evaluacion import ReanudarEvaluacionUseCase
from src.actividad_evaluativa.use_cases.registrar_respuesta import RegistrarRespuestaUseCase
from src.actividad_evaluativa.use_cases.suspender_evaluacion import SuspenderEvaluacionUseCase
from src.shared.frameworks.db import unidad_de_trabajo
from tests._reloj import RelojDePrueba
from tests.step_defs.actividad_evaluativa._constancia_api import (
    Aula,
    crear_actividad,
    finalizar,
    iniciar,
    limpiar,
    pedir,
    preparar_aula,
    responder,
)
from tests.step_defs.actividad_evaluativa._eliminacion_api import (
    eliminar_actividad,
    eliminar_sesion,
)
from tests.unit.inc3._fakes import DOCENTE_DE_PRUEBA, FakeEventStore, FakePreguntaConsultaPort
from tests.unit.inc3.test_cerrar_actividad_use_case import _crear_actividad as _crear_en_store
from tests.unit.inc3.test_cerrar_actividad_use_case import (
    _EventStoreQueChoca,
    _iniciar_evaluacion,
    _resumen_de,
    _use_case,
)
from tests.unit.inc3.test_modificar_periodo_disponibilidad_use_case import (
    FakeEvaluacionActivaQueryPort,
)
from tests.unit.inc3.test_verificar_vencimientos_use_case import _crear_actividad as _crear_vencible
from tests.unit.inc3.test_verificar_vencimientos_use_case import (
    _crear_evaluacion_en_curso,
)
from tests.unit.inc3.test_verificar_vencimientos_use_case import (
    _EventStoreQueChoca as _StoreQueChocaVerificador,
)
from tests.unit.inc3.test_verificar_vencimientos_use_case import (
    _resumen_en_curso,
)
from tests.unit.inc3.test_verificar_vencimientos_use_case import _use_case as _verificador

pytestmark = pytest.mark.historia("US-RT-03")

FEATURE = "../../features/actividad_evaluativa/US-RT-03-cierre-y-nota-final.feature"

ESCENARIOS = [
    "Responder una actividad cerrada",
    "Reanudar una actividad cerrada",
    "Cierre con un choque de concurrencia",
    "Repetir el cierre",
    "El verificador termina lo que quedó",
    "Un choque no corta el verificador",
    "La nota no cuenta actividades sin terminar",
    "Una actividad abierta tampoco cuenta",
    "No se cierra con una actividad programada",
    "No se cierra con una actividad abierta",
    "Se cierra cuando todas terminaron",
    "Una eliminada no bloquea ni cuenta",
]


def _registrar(nombre: str) -> None:
    def prueba() -> None:
        pass

    prueba.__name__ = "test_" + "".join(c if c.isalnum() else "_" for c in nombre.lower())
    globals()[prueba.__name__] = scenario(FEATURE, nombre)(prueba)


for _nombre in ESCENARIOS:
    _registrar(_nombre)


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture(autouse=True)
def base_limpia():
    """Vacía la base antes y después de cada escenario."""
    run(limpiar())
    yield
    run(limpiar())


@pytest.fixture
def ctx():
    """Estado compartido entre los pasos de un escenario."""
    return {}


@given("un docente asignado a una comisión con estudiantes")
def _aula(ctx):
    aula = run(preparar_aula())
    # La sesión en vivo de la preparación bloquearía el cierre por otra causa.
    assert run(eliminar_sesion(aula.sesion_id, aula.docente)).status_code == 204
    ctx["aula"] = aula


# --- Auxiliares de la base ---


async def _sembrar(aula: Aula, apertura: timedelta, cierre: timedelta, titulo: str) -> str:
    """Una actividad de la comisión con esas fechas relativas a hoy, creada directo en el event store."""
    ahora = datetime.now(UTC)
    creada = ActividadEvaluativaCreada(
        actividad_id=uuid.uuid4(),
        materia_id=uuid.UUID(aula.materia_id),
        fecha_apertura=ahora + apertura,
        fecha_cierre=ahora + cierre,
        cantidad_preguntas=1,
        cantidad_intentos_permitidos=1,
        titulo=titulo,
        comisiones_ids=frozenset({uuid.UUID(aula.comision_id)}),
        ocurrido_en=ahora,
    )
    async with unidad_de_trabajo() as session:
        await SQLAlchemyEventStore(session).append(
            "ActividadEvaluativaPeriodoAbierto", creada.actividad_id, 0, [para_almacenar(creada)]
        )
    return str(creada.actividad_id)


async def _cerrar_la_comision(aula: Aula):
    return await pedir("POST", f"/comisiones/{aula.comision_id}/cerrar", aula.docente)


async def _vista_previa(aula: Aula) -> list[dict]:
    respuesta = await pedir(
        "POST",
        f"/analytics/comisiones/{aula.comision_id}/resultado-final/vista-previa",
        aula.docente,
        json={"peso_evaluaciones": 1, "no_realizada_cuenta_cero": True},
    )
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()["filas"]


async def _comision_cerrada(aula: Aula) -> bool:
    async with unidad_de_trabajo() as session:
        cerrada_en = (
            await session.execute(
                text("SELECT cerrada_en FROM comision WHERE id = CAST(:id AS uuid)"),
                {"id": aula.comision_id},
            )
        ).scalar_one()
    return cerrada_en is not None


# --- A. Una actividad cerrada no recibe respuestas (casos de uso con fakes) ---


async def _actividad_cerrada_a_mano_con_evaluacion(suspendida: bool):
    store = FakeEventStore()
    ahora = datetime.now(UTC)
    actividad_id = uuid.uuid4()
    materia_id, pregunta_id, estudiante_id = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    await store.append(
        AGGREGATE_TYPE,
        actividad_id,
        0,
        [
            EventoParaAlmacenar(
                event_type="ActividadEvaluativaCreada",
                payload={
                    "actividad_id": str(actividad_id),
                    "materia_id": str(materia_id),
                    "fecha_apertura": (ahora - timedelta(days=1)).isoformat(),
                    "fecha_cierre": (ahora + timedelta(days=6)).isoformat(),
                    "cantidad_preguntas": 1,
                    "cantidad_intentos_permitidos": 1,
                    "ocurrido_en": ahora.isoformat(),
                },
            ),
            EventoParaAlmacenar(
                event_type="ActividadEvaluativaCerrada",
                payload={"actividad_id": str(actividad_id), "ocurrido_en": ahora.isoformat()},
            ),
        ],
    )
    evaluacion_id = Evaluacion.id_para(actividad_id, estudiante_id)
    eventos = [
        EventoParaAlmacenar(
            event_type="EvaluacionIniciada",
            payload={
                "evaluacion_id": str(evaluacion_id),
                "actividad_id": str(actividad_id),
                "estudiante_id": str(estudiante_id),
                "preguntas_asignadas": [{"pregunta_id": str(pregunta_id), "orden": 0}],
                "ocurrido_en": ahora.isoformat(),
            },
        )
    ]
    await store.append(AGGREGATE_TYPE_EVALUACION, evaluacion_id, 0, eventos)
    if suspendida:
        await SuspenderEvaluacionUseCase(store, RelojDePrueba()).execute(
            evaluacion_id, estudiante_id
        )
    return store, materia_id, evaluacion_id, estudiante_id, pregunta_id


@given("una evaluación en curso de una actividad que el docente cerró a mano")
def _en_curso_de_cerrada(ctx):
    ctx["armado"] = run(_actividad_cerrada_a_mano_con_evaluacion(False))


@when("el estudiante responde una pregunta")
def _responde(ctx):
    store, materia_id, evaluacion_id, estudiante_id, pregunta_id = ctx["armado"]
    consulta = FakePreguntaConsultaPort()
    consulta.ids_activas[materia_id] = [pregunta_id]
    caso = RegistrarRespuestaUseCase(consulta, store, RelojDePrueba())
    try:
        run(caso.execute(evaluacion_id, estudiante_id, pregunta_id, {"opcion_indice": 0}))
        ctx["error"] = None
    except Exception as error:  # noqa: BLE001
        ctx["error"] = error


@then("se rechaza como fuera de período y no se registra la respuesta")
def _rechazada(ctx):
    store, _, evaluacion_id, _, _ = ctx["armado"]
    assert isinstance(ctx["error"], FueraDePeriodo)
    eventos = run(store.load(AGGREGATE_TYPE_EVALUACION, evaluacion_id))
    assert [e.event_type for e in eventos] == ["EvaluacionIniciada"]


@given("una evaluación suspendida de una actividad cerrada a mano")
def _suspendida_de_cerrada(ctx):
    ctx["armado"] = run(_actividad_cerrada_a_mano_con_evaluacion(True))


@when("el estudiante intenta reanudarla")
def _reanuda(ctx):
    store, _, evaluacion_id, estudiante_id, _ = ctx["armado"]
    try:
        run(ReanudarEvaluacionUseCase(store, RelojDePrueba()).execute(evaluacion_id, estudiante_id))
        ctx["error"] = None
    except Exception as error:  # noqa: BLE001
        ctx["error"] = error


@then("se rechaza como fuera de período")
def _reanudar_rechazada(ctx):
    assert isinstance(ctx["error"], FueraDePeriodo)


# --- B. El cierre no queda a medias y se puede repetir ---


@given("una actividad con tres evaluaciones en curso y una de ellas choca al finalizarse")
def _tres_con_choque(ctx):
    async def armar():
        store = _EventStoreQueChoca()
        ahora = datetime.now(UTC)
        actividad_id = await _crear_en_store(store, ahora, ahora + timedelta(days=7))
        evaluaciones = [await _iniciar_evaluacion(store, actividad_id) for _ in range(3)]
        store.choca_en = evaluaciones[0]
        return store, actividad_id, evaluaciones

    ctx["cierre"] = run(armar())


@when("el docente la cierra")
def _cierra(ctx):
    store, actividad_id, evaluaciones = ctx["cierre"]
    query = FakeEvaluacionActivaQueryPort([_resumen_de(actividad_id, e) for e in evaluaciones])
    ctx["caso"] = _use_case(store, query)
    try:
        run(ctx["caso"].execute(actividad_id, docente_id=DOCENTE_DE_PRUEBA))
        ctx["error"] = None
    except Exception as error:  # noqa: BLE001
        ctx["error"] = error


@then("el cierre responde bien y las otras dos quedan finalizadas")
def _otras_dos(ctx):
    store, _, evaluaciones = ctx["cierre"]
    assert ctx["error"] is None
    tipos = [run(store.load(AGGREGATE_TYPE_EVALUACION, e))[-1].event_type for e in evaluaciones]
    assert tipos == ["EvaluacionIniciada", "EvaluacionFinalizada", "EvaluacionFinalizada"]


@given("una actividad cerrada que dejó una evaluación sin finalizar")
def _cerrada_con_resto(ctx):
    async def armar():
        store = FakeEventStore()
        ahora = datetime.now(UTC)
        actividad_id = await _crear_en_store(store, ahora, ahora + timedelta(days=7))
        evaluacion_id = await _iniciar_evaluacion(store, actividad_id)
        query = FakeEvaluacionActivaQueryPort([_resumen_de(actividad_id, evaluacion_id)])
        caso = _use_case(store, query)
        await caso.execute(actividad_id, docente_id=DOCENTE_DE_PRUEBA)
        flujo = await store.load(AGGREGATE_TYPE_EVALUACION, evaluacion_id)
        store._streams[(AGGREGATE_TYPE_EVALUACION, evaluacion_id)] = flujo[:-1]
        return store, actividad_id, evaluacion_id, caso

    ctx["repetir"] = run(armar())


@when("el docente vuelve a cerrarla")
def _vuelve_a_cerrar(ctx):
    store, actividad_id, _, caso = ctx["repetir"]
    ctx["antes"] = len(run(store.load(AGGREGATE_TYPE, actividad_id)))
    try:
        run(caso.execute(actividad_id, docente_id=DOCENTE_DE_PRUEBA))
        ctx["error"] = None
    except Exception as error:  # noqa: BLE001
        ctx["error"] = error


@then("responde bien, finaliza la que quedó, no agrega eventos y no vuelve a avisar por correo")
def _repetido(ctx):
    store, actividad_id, evaluacion_id, _ = ctx["repetir"]
    assert ctx["error"] is None
    assert len(run(store.load(AGGREGATE_TYPE, actividad_id))) == ctx["antes"]
    ultimo = run(store.load(AGGREGATE_TYPE_EVALUACION, evaluacion_id))[-1]
    assert ultimo.event_type == "EvaluacionFinalizada"
    # El aviso por correo lo cubre `test_no_vuelve_a_notificar_si_ya_estaba_cerrada` (unit).


@given("una actividad cerrada a mano con una evaluación en curso")
def _cerrada_a_mano_en_curso(ctx):
    async def armar():
        store = FakeEventStore()
        ahora = datetime.now(UTC)
        actividad_id = await _crear_vencible(store, ahora + timedelta(days=5))
        await store.append(
            AGGREGATE_TYPE,
            actividad_id,
            1,
            [
                EventoParaAlmacenar(
                    event_type="ActividadEvaluativaCerrada",
                    payload={"actividad_id": str(actividad_id), "ocurrido_en": ahora.isoformat()},
                )
            ],
        )
        evaluacion_id = await _crear_evaluacion_en_curso(store, actividad_id)
        return store, [(actividad_id, evaluacion_id)]

    ctx["verificador"] = run(armar())


@given("dos evaluaciones en curso de actividades vencidas y la primera choca al finalizarse")
def _dos_vencidas(ctx):
    async def armar():
        store = _StoreQueChocaVerificador()
        actividad_id = await _crear_vencible(store, datetime(2020, 1, 1, tzinfo=UTC))
        primera = await _crear_evaluacion_en_curso(store, actividad_id)
        segunda = await _crear_evaluacion_en_curso(store, actividad_id)
        store.choca_en = primera
        return store, [(actividad_id, primera), (actividad_id, segunda)]

    ctx["verificador"] = run(armar())


@when("corre el verificador de vencimientos")
def _corre_verificador(ctx):
    store, pares = ctx["verificador"]
    ctx["caso_v"] = _verificador(store, [_resumen_en_curso(a, e) for a, e in pares])
    ctx["resultados"] = [run(ctx["caso_v"].execute())]


@then("la evaluación queda finalizada")
def _finalizada(ctx):
    store, pares = ctx["verificador"]
    ultimo = run(store.load(AGGREGATE_TYPE_EVALUACION, pares[0][1]))[-1]
    assert ultimo.event_type == "EvaluacionFinalizada"


@then("la segunda queda finalizada y la primera se reintenta en la corrida siguiente")
def _reintento(ctx):
    store, pares = ctx["verificador"]
    tipo = lambda par: run(store.load(AGGREGATE_TYPE_EVALUACION, par[1]))[
        -1
    ].event_type  # noqa: E731
    assert tipo(pares[1]) == "EvaluacionFinalizada"
    assert tipo(pares[0]) == "EvaluacionIniciada"
    run(ctx["caso_v"].execute())
    assert tipo(pares[0]) == "EvaluacionFinalizada"


# --- C. Qué actividades entran en la nota final ---


@given(
    "una actividad terminada en la que una estudiante sacó 10 y otra programada para el mes que viene"
)
def _terminada_y_programada(ctx):
    aula = ctx["aula"]
    actividad_id = run(crear_actividad(aula, 1, "Terminada"))

    async def rendir():
        evaluacion = await iniciar(aula.estudiante, actividad_id)
        await responder(aula.estudiante, evaluacion, 0, True)
        await finalizar(aula.estudiante, evaluacion["id"])
        assert (
            await pedir("POST", f"/actividades/{actividad_id}/cerrar", aula.docente)
        ).status_code == 200
        await _sembrar(aula, timedelta(days=30), timedelta(days=37), "Programada")

    run(rendir())


@given("una actividad abierta que nadie inició")
def _abierta_sin_iniciar(ctx):
    ctx["abierta"] = run(crear_actividad(ctx["aula"], 1, "Abierta"))


@when("se calcula la vista previa")
def _previa(ctx):
    ctx["filas"] = run(_vista_previa(ctx["aula"]))


@then("la nota de la estudiante es 10, como si la programada no existiera")
def _nota_diez(ctx):
    assert max(f["evaluaciones"] for f in ctx["filas"] if f["evaluaciones"] is not None) == 10.0


@then("no figura en el resultado")
def _sin_figurar(ctx):
    assert all(f["evaluaciones"] is None for f in ctx["filas"])


# --- D. No se cierra una comisión con actividades sin terminar ---


@given("una comisión con una actividad programada")
def _con_programada(ctx):
    run(_sembrar(ctx["aula"], timedelta(days=30), timedelta(days=37), "Programada"))


@given("una comisión con una actividad abierta")
def _con_abierta(ctx):
    run(crear_actividad(ctx["aula"], 1, "Abierta"))


@given("una comisión cuyas actividades están cerradas, vencidas o eliminadas")
def _todas_terminadas(ctx):
    aula = ctx["aula"]

    async def armar():
        cerrada = await crear_actividad(aula, 1, "Cerrada")
        assert (
            await pedir("POST", f"/actividades/{cerrada}/cerrar", aula.docente)
        ).status_code == 200
        await _sembrar(aula, timedelta(days=-9), timedelta(days=-2), "Vencida")
        programada = await _sembrar(aula, timedelta(days=30), timedelta(days=37), "Eliminada")
        assert (await eliminar_actividad(programada, aula.docente)).status_code == 204

    run(armar())


@given("una actividad programada que el docente eliminó")
def _programada_eliminada(ctx):
    aula = ctx["aula"]

    async def armar():
        programada = await _sembrar(aula, timedelta(days=30), timedelta(days=37), "Eliminada")
        assert (await eliminar_actividad(programada, aula.docente)).status_code == 204

    run(armar())


@when("el docente intenta cerrar la comisión")
def _intenta_cerrar(ctx):
    ctx["respuesta"] = run(_cerrar_la_comision(ctx["aula"]))


@then("recibe 422 con una actividad y la comisión sigue abierta")
def _bloqueada(ctx):
    respuesta = ctx["respuesta"]
    assert respuesta.status_code == 422, respuesta.text
    assert respuesta.json()["detail"]["actividades"] == 1
    assert run(_comision_cerrada(ctx["aula"])) is False


@then("la comisión se cierra y el resultado cuenta las cerradas y las vencidas")
def _cierra_y_cuenta(ctx):
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text
    resultado = run(
        pedir(
            "GET",
            f"/analytics/comisiones/{ctx['aula'].comision_id}/resultado-final",
            ctx["aula"].docente,
        )
    )
    assert resultado.status_code == 200, resultado.text
    titulos = {a["titulo"] for a in resultado.json()["actividades"]}
    assert titulos == {"Cerrada", "Vencida"}


@then("la comisión se cierra y la actividad no figura en el resultado")
def _cierra_sin_la_eliminada(ctx):
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text
    resultado = run(
        pedir(
            "GET",
            f"/analytics/comisiones/{ctx['aula'].comision_id}/resultado-final",
            ctx["aula"].docente,
        )
    )
    assert resultado.status_code == 200, resultado.text
    assert resultado.json()["actividades"] == []
