"""Steps BDD de `US-RT-05`: bajas de comisión y de cuenta (`@backend`)."""

from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime

import pytest
from pytest_bdd import given, scenarios, then, when
from sqlalchemy import text

from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.identidad.api._apoyo_de_alta_y_baja import (
    admin_suelto,
    contar,
    crear_aula,
    limpiar_todo,
    pedir,
    sin_estudiantes,
)
from tests.integration.inc6._helpers import crear_estudiante
from tests.step_defs.actividad_evaluativa._eliminacion_api import crear_actividad, preparar_aula

pytestmark = pytest.mark.historia("US-RT-05")

scenarios("../../features/identidad/US-RT-05-bajas-de-comisiones.feature")


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture(autouse=True)
def base_limpia():
    """Cada escenario arma su comisión; no se heredan entre sí."""
    run(limpiar_todo())
    yield
    run(limpiar_todo())


@pytest.fixture
def ctx() -> dict:
    return {}


def _codigo(respuesta) -> str:
    return respuesta.json()["detail"]["codigo"]


# --- Bajas que miran lo que las usa ---


@given("una comisión sin estudiantes con una actividad o una sesión en vivo")
def _con_actividad_y_sesion(ctx):
    aula = run(preparar_aula())
    run(sin_estudiantes())
    run(crear_actividad(aula))
    ctx["comision_id"] = aula.comision_id


@given("una comisión sin estudiantes, actividades ni sesiones")
def _sin_nada(ctx):
    ctx["aula"] = run(crear_aula())
    ctx["comision_id"] = ctx["aula"].comision_id


@when("el administrador la elimina")
def _eliminar_comision(ctx):
    ctx["respuesta"] = run(pedir("DELETE", f"/comisiones/{ctx['comision_id']}", admin_suelto()))


@then("queda dada de baja y la actividad o la sesión siguen apuntando a una comisión existente")
def _baja_con_actividad(ctx):
    assert ctx["respuesta"].status_code == 200
    assert ctx["respuesta"].json()["activa"] is False
    assert run(contar("comision", "id = :id", id=ctx["comision_id"])) == 1
    assert run(contar("events", "aggregate_type = 'ActividadEvaluativaEnVivo'")) >= 1


@then("se borra y responde 204")
def _borrada(ctx):
    assert ctx["respuesta"].status_code == 204
    assert run(contar("comision", "id = :id", id=ctx["comision_id"])) == 0


@given("un estudiante que figura en el ranking de una sesión en vivo")
def _estudiante_en_el_ranking(ctx):
    aula = run(crear_aula())
    estudiante_id, _ = run(crear_estudiante(aula.comision_id))

    async def _ranking() -> None:
        async with unidad_de_trabajo() as session:
            await session.execute(
                text(
                    "INSERT INTO ranking_por_sesion "
                    "(sesion_id, estudiante_id, puntaje_acumulado, ultima_actualizacion) "
                    "VALUES (:s, :e, 10, :a)"
                ),
                {"s": uuid.uuid4(), "e": uuid.UUID(estudiante_id), "a": datetime.now(UTC)},
            )

    run(_ranking())
    ctx["estudiante_id"] = estudiante_id


@when("el administrador elimina su cuenta")
def _eliminar_cuenta(ctx):
    ctx["respuesta"] = run(pedir("DELETE", f"/usuarios/{ctx['estudiante_id']}", admin_suelto()))


@then("queda deshabilitada y el ranking conserva su nombre")
def _deshabilitada(ctx):
    assert ctx["respuesta"].status_code == 200
    assert ctx["respuesta"].json()["deshabilitada"] is True
    assert run(contar("usuario", "id = :id", id=ctx["estudiante_id"])) == 1
