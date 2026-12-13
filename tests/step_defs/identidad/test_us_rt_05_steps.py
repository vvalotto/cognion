"""Steps BDD de `US-RT-05`: altas, invitaciones y bajas de comisión (`@backend`)."""

from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime

import pytest
from pytest_bdd import given, scenarios, then, when
from sqlalchemy import text

from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.identidad.api._apoyo_de_alta_y_baja import (
    CLAVE,
    admin_suelto,
    contar,
    crear_aula,
    dar_de_baja,
    invitar,
    limpiar_todo,
    pedir,
    registrar,
    registrar_juntos,
    sin_estudiantes,
    sin_sesiones,
)
from tests.integration.inc6._helpers import crear_estudiante
from tests.step_defs.actividad_evaluativa._eliminacion_api import crear_actividad, preparar_aula

pytestmark = pytest.mark.historia("US-RT-05")

scenarios("../../features/identidad/US-RT-05-comisiones-e-invitaciones.feature")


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


# --- A. Una sola regla de alta ---


@given("una comisión dada de baja")
def _comision_de_baja(ctx):
    ctx["aula"] = run(crear_aula())
    run(dar_de_baja(ctx["aula"].comision_id))


@when("un estudiante se autoregistra en ella")
def _autoregistro(ctx):
    ctx["respuesta"] = run(
        pedir(
            "POST",
            "/identidad/autoregistro/estudiante",
            json={
                "nombre": "Estudiante",
                "email": f"e.{uuid.uuid4()}@fiuner.edu.ar",
                "password": CLAVE,
                "comision_id": ctx["aula"].comision_id,
            },
        )
    )


@then("se rechaza porque la comisión está deshabilitada y no se crea la cuenta")
def _rechazo_de_baja(ctx):
    assert ctx["respuesta"].status_code == 422
    assert _codigo(ctx["respuesta"]) == "comision_deshabilitada"
    assert run(contar("estudiante")) == 0


@given("una invitación emitida y la comisión después cerrada")
def _invitacion_y_cierre(ctx):
    ctx["aula"] = run(crear_aula())
    ctx["invitacion"] = run(invitar(ctx["aula"]))
    cierre = run(
        pedir("POST", f"/comisiones/{ctx['aula'].comision_id}/cerrar", ctx["aula"].docente)
    )
    assert cierre.status_code == 200, cierre.text


@given("una invitación emitida y la comisión después dada de baja")
def _invitacion_y_baja(ctx):
    ctx["aula"] = run(crear_aula())
    ctx["invitacion"] = run(invitar(ctx["aula"]))
    run(dar_de_baja(ctx["aula"].comision_id))


@when("un estudiante se registra con esa invitación")
def _registro_con_invitacion(ctx):
    ctx["respuesta"] = run(registrar(ctx["invitacion"]["token"]))


@then(
    "se rechaza porque la comisión está cerrada, no se crea la cuenta y la invitación no se consume"
)
def _rechazo_de_cierre(ctx):
    assert ctx["respuesta"].status_code == 422
    assert _codigo(ctx["respuesta"]) == "comision_cerrada"
    assert run(contar("estudiante")) == 0
    assert run(contar("invitacion", "usada_en IS NOT NULL")) == 0


@given("una comisión dada de baja con un docente asignado")
def _baja_con_docente(ctx):
    _comision_de_baja(ctx)


@when("el docente genera una invitación individual o un link grupal")
def _genera_invitaciones(ctx):
    aula = ctx["aula"]
    ctx["respuestas"] = [
        run(
            pedir(
                "POST",
                f"/comisiones/{aula.comision_id}/invitaciones",
                aula.docente,
                json={"docente_id": str(aula.docente_id)},
            )
        ),
        run(
            pedir(
                "POST",
                f"/comisiones/{aula.comision_id}/invitaciones-grupales",
                aula.docente,
                json={},
            )
        ),
    ]


@then("se rechaza porque la comisión está deshabilitada")
def _rechazo_de_generar(ctx):
    for respuesta in ctx["respuestas"]:
        assert respuesta.status_code == 422
        assert _codigo(respuesta) == "comision_deshabilitada"


# --- B. Invitación de un solo uso ---


@given("una invitación individual vigente")
def _individual_vigente(ctx):
    ctx["aula"] = run(crear_aula())
    ctx["invitacion"] = run(invitar(ctx["aula"]))


@when("ocho estudiantes distintos la usan al mismo tiempo")
def _ocho_juntos(ctx):
    ctx["respuestas"] = run(registrar_juntos(ctx["invitacion"]["token"], 8))


@then("se crea una sola cuenta y los otros siete reciben invitación ya usada")
def _una_sola_cuenta(ctx):
    estados = sorted(r.status_code for r in ctx["respuestas"])
    assert estados == [201] + [422] * 7
    assert {_codigo(r) for r in ctx["respuestas"] if r.status_code == 422} == {"invitacion_usada"}
    assert run(contar("estudiante")) == 1


@given("una invitación individual vigente y un correo ya registrado")
def _vigente_y_correo_ocupado(ctx):
    aula = run(crear_aula())
    ocupado = f"ocupado.{uuid.uuid4()}@fiuner.edu.ar"
    primera = run(invitar(aula))
    assert run(registrar(primera["token"], ocupado)).status_code == 201
    ctx.update(aula=aula, invitacion=run(invitar(aula)), ocupado=ocupado)


@when("un estudiante se registra con ese correo")
def _registro_con_correo(ctx):
    ctx["respuesta"] = run(registrar(ctx["invitacion"]["token"], ctx["ocupado"]))


@then("se rechaza por correo repetido y la invitación sigue vigente")
def _correo_repetido(ctx):
    assert ctx["respuesta"].status_code == 409
    assert run(contar("invitacion", "usada_en IS NULL")) == 1


# --- C y D. Bajas que miran lo que las usa ---


@given("una comisión sin estudiantes con una invitación pendiente")
def _con_invitacion(ctx):
    ctx["aula"] = run(crear_aula())
    ctx["comision_id"] = ctx["aula"].comision_id
    ctx["invitacion"] = run(invitar(ctx["aula"]))


@given("una comisión sin estudiantes ni invitaciones con una actividad o una sesión en vivo")
def _con_actividad_y_sesion(ctx):
    aula = run(preparar_aula())
    run(sin_estudiantes())
    run(crear_actividad(aula))
    ctx["comision_id"] = aula.comision_id


@given("una comisión sin estudiantes, invitaciones, actividades ni sesiones")
def _sin_nada(ctx):
    ctx["aula"] = run(crear_aula())
    ctx["comision_id"] = ctx["aula"].comision_id


@when("el administrador la elimina")
def _eliminar_comision(ctx):
    ctx["respuesta"] = run(pedir("DELETE", f"/comisiones/{ctx['comision_id']}", admin_suelto()))


@then("queda dada de baja, responde 200 y la invitación se conserva")
def _baja_con_invitacion(ctx):
    assert ctx["respuesta"].status_code == 200
    assert ctx["respuesta"].json()["activa"] is False
    assert run(contar("invitacion", "token = :t", t=ctx["invitacion"]["token"])) == 1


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
