"""Steps BDD de `US-RT-08`: sesión de cuentas dadas de baja y alcance de cada docente (`@backend`).

Los tres primeros escenarios corren contra la API y la base; los otros tres contra los casos de
uso con dobles, porque lo que prueban es la regla y no el armado de una evaluación completa.
"""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from pytest_bdd import given, scenarios, then, when
from sqlalchemy import text

from src.actividad_evaluativa.entities.errors import (
    ComisionNoAutorizada,
    EvaluacionNoAutorizada,
    MateriaNoAutorizada,
)
from src.actividad_evaluativa.use_cases.verificar_autorizacion_comision import (
    VerificarAutorizacionComisionService,
)
from src.shared.frameworks.db import unidad_de_trabajo
from tests._cuentas_de_prueba import cuentas_reales
from tests.integration.identidad.api._apoyo_de_alta_y_baja import pedir
from tests.integration.transversal import test_sesion_de_cuentas_dadas_de_baja as baja
from tests.unit.actividad_evaluativa.use_cases import test_obtener_revision_como_docente as revision
from tests.unit.inc3._fakes import FakeComisionConsultaPort
from tests.unit.inc6 import test_listar_sesiones_en_vivo_use_case as listado

pytestmark = pytest.mark.historia("US-RT-08")

scenarios("../../features/transversal/US-RT-08-sesion-y-alcance-docente.feature")


@pytest.fixture
def contexto() -> dict:
    """Estado compartido entre los pasos de un escenario."""
    return {}


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


# --- Escenario 1: la baja corta la sesión ---


@given("un docente con la sesión abierta")
def _docente_con_sesion(contexto):
    contexto["aula"] = run(baja._con_aula())


@when("el administrador da de baja su cuenta")
def _dar_de_baja(contexto):
    aula = contexto["aula"]
    with cuentas_reales():
        run(pedir("DELETE", f"/usuarios/{aula.docente_id}", aula.admin))


@then("su siguiente pedido con el mismo token responde 401")
def _responde_401(contexto):
    with cuentas_reales():
        assert run(pedir("GET", "/materias", contexto["aula"].docente)).status_code == 401


# --- Escenario 2: el canal en vivo ---


@given("un docente con token vigente y la cuenta dada de baja")
def _docente_dado_de_baja(contexto):
    contexto["sesion_id"], contexto["token"] = baja._docente_de_una_sesion()
    baja._dar_de_baja_la_cuenta_de(contexto["token"])


@when("intenta conectarse al canal de una sesión de su comisión")
def _conectar(contexto):
    from fastapi.testclient import TestClient
    from starlette.websockets import WebSocketDisconnect

    from src.app import app

    ruta = f"/sesiones-en-vivo/{contexto['sesion_id']}/canal?token={contexto['token']}"
    with cuentas_reales(), TestClient(app) as client:
        try:
            with client.websocket_connect(ruta):
                contexto["rechazo"] = None
        except WebSocketDisconnect as error:
            contexto["rechazo"] = error.code


@then("se rechaza la conexión")
def _rechazada(contexto):
    assert contexto["rechazo"] == 1008


# --- Escenario 3: el bloqueo temporal ---


@given("un docente con la sesión abierta y la cuenta bloqueada por intentos fallidos")
def _docente_bloqueado(contexto):
    aula = run(baja._con_aula())
    contexto["aula"] = aula

    async def bloquear():
        async with unidad_de_trabajo() as session:
            await session.execute(
                text("UPDATE usuario SET bloqueada = TRUE, bloqueada_hasta = :h WHERE id = :id"),
                {"id": aula.docente_id, "h": datetime.now(UTC) + timedelta(minutes=15)},
            )

    run(bloquear())


@when("pide algo con el mismo token")
def _pedir_algo(contexto):
    with cuentas_reales():
        contexto["respuesta"] = run(pedir("GET", "/materias", contexto["aula"].docente))


@then("el pedido se atiende")
def _atendido(contexto):
    assert contexto["respuesta"].status_code == 200


# --- Escenario 4: la revisión ---


@given("un docente sin asignación a la comisión del estudiante")
def _docente_ajeno_a_la_revision(contexto):
    contexto["caso"] = run(revision._armar())


@when("pide la revisión de su evaluación")
def _pedir_revision(contexto):
    use_case, evaluacion_id, _ = contexto["caso"]
    try:
        run(use_case.execute(evaluacion_id, uuid4()))
    except EvaluacionNoAutorizada:
        contexto["codigo"] = 403


@then("responde 403")
def _403(contexto):
    assert contexto["codigo"] == 403


# --- Escenario 5: el listado ---


@given("un docente sin asignación a una comisión")
def _docente_ajeno_a_la_comision(contexto):
    contexto["use_case"] = listado._armar()[0]


@when("lista las sesiones en vivo de esa comisión")
def _listar(contexto):
    from src.shared.entities.tipo_perfil import TipoPerfil

    try:
        run(
            contexto["use_case"].execute(
                uuid4(), TipoPerfil.DOCENTE, uuid4(), listado.DEFAULT_ESTADOS
            )
        )
    except ComisionNoAutorizada:
        contexto["codigo"] = 403


# --- Escenario 6: sin identificador ---


@given("un caso de uso de actividades que recibe a un docente sin identificador")
def _servicio_de_autorizacion(contexto):
    contexto["servicio"] = VerificarAutorizacionComisionService(FakeComisionConsultaPort())


@when("se lo ejecuta")
def _ejecutar_sin_identificador(contexto):
    rechazos = []
    for verificar in (
        contexto["servicio"].verificar_comision,
        contexto["servicio"].verificar_materia,
    ):
        try:
            run(verificar(None, uuid4()))
        except (ComisionNoAutorizada, MateriaNoAutorizada):
            rechazos.append(True)
    contexto["rechazos"] = rechazos


@then("se rechaza y solo el administrador queda sin filtro")
def _rechazado_sin_filtro(contexto):
    assert contexto["rechazos"] == [True, True]
