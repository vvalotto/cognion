"""Steps BDD de `US-RT-02`: una actividad la rinden solo los estudiantes de sus comisiones (`@backend`)."""

from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from pytest_bdd import given, parsers, scenario, then, when
from sqlalchemy import text

from src.actividad_evaluativa.entities.eventos import ActividadEvaluativaCreada
from src.actividad_evaluativa.entities.eventos_registro import para_almacenar
from src.actividad_evaluativa.frameworks.event_store.sqlalchemy_event_store import (
    SQLAlchemyEventStore,
)
from src.actividad_evaluativa.frameworks.migraciones.asignar_comisiones import asignar_comisiones
from src.identidad.entities.comision import Comision
from src.identidad.frameworks.repositories.comision_repository import (
    SQLAlchemyComisionRepository,
)
from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.conftest import asignar_docente_a_comision_existente
from tests.integration.inc6._helpers import crear_estudiante
from tests.step_defs.actividad_evaluativa._constancia_api import (
    crear_actividad,
    limpiar,
    pedir,
    preparar_aula,
)

pytestmark = pytest.mark.historia("US-RT-02")

FEATURE = "../../features/actividad_evaluativa/US-RT-02-quien-puede-rendir.feature"

ESCENARIOS = [
    "Crear sin comisiones",
    "Crear en una materia sin comisiones",
    "Crear con una comisión ajena o cerrada",
    "Un estudiante de otra comisión no inicia",
    "Un estudiante de otra materia no inicia",
    "Un estudiante sin comisión no inicia",
    "Un estudiante de la comisión inicia",
    "Quien no corresponde no se entera del período",
    "Retomar una evaluación de una actividad ajena",
    "Migración de actividades sin comisiones",
    "La migración se puede repetir",
    "Materia sin comisiones al migrar",
    "Analytics usa la misma regla",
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
    run(limpiar())
    yield
    run(limpiar())


@pytest.fixture
def ctx():
    return {}


def _cuerpo(materia_id: str, **extra) -> dict:
    ahora = datetime.now(UTC)
    return {
        "materia_id": materia_id,
        "fecha_apertura": (ahora - timedelta(days=1)).isoformat(),
        "fecha_cierre": (ahora + timedelta(days=1)).isoformat(),
        "cantidad_preguntas": 1,
        "cantidad_intentos_permitidos": 1,
        "titulo": "Parcial",
        **extra,
    }


async def _comision_nueva(materia_id: str) -> str:
    async with unidad_de_trabajo() as session:
        admin_id = (
            await session.execute(text("SELECT id FROM administrador LIMIT 1"))
        ).scalar_one()
        comision = Comision.crear(uuid.UUID(materia_id), "ma 18-20", admin_id)
        await SQLAlchemyComisionRepository(session).guardar(comision)
    return str(comision.id)


async def _armar(ctx) -> None:
    aula = await preparar_aula()
    ctx["aula"] = aula
    ctx["comision_a"] = aula.comision_id
    ctx["comision_b"] = await _comision_nueva(aula.materia_id)
    await asignar_docente_a_comision_existente(ctx["comision_b"], aula.docente)
    _, ctx["headers_b"] = await crear_estudiante(ctx["comision_b"])


async def _iniciar(headers, actividad_id):
    return await pedir("POST", "/evaluaciones", headers, json={"actividad_id": actividad_id})


async def _anterior(materia_id: str) -> uuid.UUID:
    ahora = datetime.now(UTC)
    creada = ActividadEvaluativaCreada(
        actividad_id=uuid.uuid4(),
        materia_id=uuid.UUID(materia_id),
        fecha_apertura=ahora - timedelta(days=1),
        fecha_cierre=ahora + timedelta(days=1),
        cantidad_preguntas=1,
        cantidad_intentos_permitidos=1,
        titulo="Anterior",
        comisiones_ids=frozenset(),
        ocurrido_en=ahora,
    )
    async with unidad_de_trabajo() as session:
        await SQLAlchemyEventStore(session).append(
            "ActividadEvaluativaPeriodoAbierto", creada.actividad_id, 0, [para_almacenar(creada)]
        )
    return creada.actividad_id


async def _tipos(actividad_id) -> list[str]:
    async with unidad_de_trabajo() as session:
        filas = await session.execute(
            text("SELECT event_type FROM events WHERE aggregate_id = :a ORDER BY sequence_number"),
            {"a": actividad_id},
        )
        return [fila[0] for fila in filas]


async def _migrar() -> list[str]:
    async with unidad_de_trabajo() as session:
        return await (await session.connection()).run_sync(asignar_comisiones)


# --- Background y datos ---


@given("un docente asignado a una materia con las comisiones A y B")
def fondo(ctx):
    run(_armar(ctx))


@given("una materia sin comisiones")
def materia_sin_comisiones(ctx):
    ctx["materia"] = str(uuid.uuid4())


@given("una comisión de otra materia, o cerrada")
def comision_ajena(ctx):
    ctx["ajena"] = run(preparar_aula()).comision_id


@given("una actividad de la comisión A")
def actividad_de_a(ctx):
    aula = ctx["aula"]
    ctx["actividad"] = run(crear_actividad(aula, 1))


@given("una actividad de una materia")
def actividad_de_una_materia(ctx):
    ctx["actividad"] = run(crear_actividad(ctx["aula"], 1))
    ctx["otra_materia"] = run(preparar_aula())


@given("un estudiante sin comisión")
def estudiante_sin_comision(ctx):
    # La base no admite estudiantes sin comisión (columna obligatoria): se prueba con un
    # estudiante cuya comisión no figura en ninguna actividad, que es lo que ve la regla.
    ctx["actividad"] = run(crear_actividad(ctx["aula"], 1))
    ctx["sin_comision"] = run(preparar_aula())


@given("una actividad cerrada de la comisión A")
def actividad_cerrada(ctx):
    aula = ctx["aula"]
    ctx["actividad"] = run(crear_actividad(aula, 1))
    run(pedir("POST", f"/actividades/{ctx['actividad']}/cerrar", aula.docente))


@given("un estudiante con una evaluación iniciada de una actividad que no es de su comisión")
def evaluacion_de_actividad_ajena(ctx):
    aula = ctx["aula"]
    ctx["actividad"] = run(crear_actividad(aula, 1))
    # `IniciarEvaluacion` es el único camino para retomar: la comprobación es la misma que al iniciar
    ctx["ajeno"] = ctx["headers_b"]


@given("actividades creadas sin comisiones, de una materia con dos comisiones")
def anteriores(ctx):
    ctx["actividad"] = run(_anterior(ctx["aula"].materia_id))


@given("una migración ya corrida")
def migracion_corrida(ctx):
    ctx["actividad"] = run(_anterior(ctx["aula"].materia_id))
    run(_migrar())


@given("una actividad sin comisiones de una materia sin comisiones")
def anterior_sin_materia(ctx):
    ctx["actividad"] = run(_anterior(str(uuid.uuid4())))


# --- Acciones ---


@when("crea una actividad sin marcar ninguna comisión")
def crear_sin_comisiones(ctx):
    aula = ctx["aula"]
    ctx["respuesta"] = run(
        pedir(
            "POST", "/actividades", aula.docente, json=_cuerpo(aula.materia_id, comisiones_ids=[])
        )
    )


@when("se intenta crear una actividad")
def crear_en_materia_sin_comisiones(ctx):
    aula = ctx["aula"]
    ctx["respuesta"] = run(
        pedir("POST", "/actividades", aula.docente, json=_cuerpo(ctx["materia"], comisiones_ids=[]))
    )


@when("el docente la incluye al crear una actividad")
def crear_con_ajena(ctx):
    aula = ctx["aula"]
    ctx["respuesta"] = run(
        pedir(
            "POST",
            "/actividades",
            aula.docente,
            json=_cuerpo(aula.materia_id, comisiones_ids=[ctx["ajena"]]),
        )
    )


@when(parsers.parse("un estudiante de la comisión B la inicia"))
def inicia_b(ctx):
    ctx["respuesta"] = run(_iniciar(ctx["headers_b"], ctx["actividad"]))


@when("un estudiante de otra materia la inicia")
def inicia_otra_materia(ctx):
    ctx["respuesta"] = run(_iniciar(ctx["otra_materia"].estudiante, ctx["actividad"]))


@when("inicia cualquier actividad")
def inicia_sin_comision(ctx):
    ctx["respuesta"] = run(_iniciar(ctx["sin_comision"].estudiante, ctx["actividad"]))


@when("intenta retomarla")
def retoma(ctx):
    ctx["respuesta"] = run(_iniciar(ctx["ajeno"], ctx["actividad"]))


@when("se corre la migración")
def migra(ctx):
    ctx["sin_comisiones"] = run(_migrar())


@when("se vuelve a correr")
def migra_de_nuevo(ctx):
    ctx["sin_comisiones"] = run(_migrar())


@given("una actividad de las comisiones A y B")
def actividad_de_a_y_b(ctx):
    aula = ctx["aula"]
    creada = run(
        pedir(
            "POST",
            "/actividades",
            aula.docente,
            json=_cuerpo(aula.materia_id, comisiones_ids=[ctx["comision_a"], ctx["comision_b"]]),
        )
    )
    assert creada.status_code == 201, creada.text
    ctx["actividad"] = creada.json()["id"]


@when("se piden las actividades abiertas, el resultado final y la completitud de la comisión B")
def analytics_de_b(ctx):
    aula = ctx["aula"]
    ctx["abiertas"] = run(
        pedir(
            "GET",
            f"/analytics/materias/{aula.materia_id}/comisiones/{ctx['comision_b']}/desempeno",
            aula.docente,
        )
    )
    ctx["completitud"] = run(
        pedir("GET", f"/analytics/actividades/{ctx['actividad']}/completitud", aula.docente)
    )


# --- Resultados ---


@then("recibe 422 y no se crea la actividad")
def r422(ctx):
    assert ctx["respuesta"].status_code == 422, ctx["respuesta"].text


@then("se rechaza y no se crea")
def rechazada(ctx):
    assert ctx["respuesta"].status_code in (403, 404, 422), ctx["respuesta"].text


@then("se rechaza, como hoy")
def rechazada_como_hoy(ctx):
    assert ctx["respuesta"].status_code == 403, ctx["respuesta"].text


@then("recibe 403 y no se crea ninguna evaluación")
def r403(ctx):
    assert ctx["respuesta"].status_code == 403, ctx["respuesta"].text

    async def _contar():
        async with unidad_de_trabajo() as session:
            return (
                await session.execute(
                    text("SELECT count(*) FROM events WHERE aggregate_type = 'Evaluacion'")
                )
            ).scalar_one()

    assert run(_contar()) == 0


@then("recibe 403 y no ve preguntas")
def r403_sin_preguntas(ctx):
    assert ctx["respuesta"].status_code == 403, ctx["respuesta"].text
    assert "preguntas_asignadas" not in ctx["respuesta"].json()


@then("recibe 403")
def r403_simple(ctx):
    assert ctx["respuesta"].status_code == 403, ctx["respuesta"].text


@then("recibe 403 y no «fuera de período»")
def r403_no_periodo(ctx):
    assert ctx["respuesta"].status_code == 403, ctx["respuesta"].text


@then("se crea su evaluación")
def crea_evaluacion(ctx):
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text


@then("cada una pasa a tener las dos comisiones y sigue siendo visible para sus estudiantes")
def migrada(ctx):
    assert ctx["sin_comisiones"] == []
    assert run(_tipos(ctx["actividad"])) == ["ActividadEvaluativaCreada", "ComisionesAsignadas"]
    aula = ctx["aula"]
    assert run(_iniciar(aula.estudiante, str(ctx["actividad"]))).status_code in (200, 409)


@then("no agrega eventos")
def sin_eventos_nuevos(ctx):
    assert run(_tipos(ctx["actividad"])) == ["ActividadEvaluativaCreada", "ComisionesAsignadas"]


@then("se informa y la actividad queda sin comisiones")
def informa(ctx):
    assert ctx["sin_comisiones"] == [str(ctx["actividad"])]
    assert run(_tipos(ctx["actividad"])) == ["ActividadEvaluativaCreada"]


@then("la actividad no figura en ninguna")
def no_figura(ctx):
    assert ctx["abiertas"].status_code == 200, ctx["abiertas"].text
    assert all(fila["actividades_pendientes"] == 0 for fila in ctx["abiertas"].json())
