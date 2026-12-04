"""Steps BDD de `US-ADJ-70` — documentación no publicada y opción fuera de rango.

Requiere una base descartable (`DATABASE_URL` inline): la limpia antes y después de cada escenario.
"""

from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from httpx import ASGITransport, AsyncClient
from pytest_bdd import given, parsers, scenarios, then, when
from sqlalchemy import text

from src.app import app
from src.servidor import DIRECTORIO_FRONTEND, crear_servidor
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import SessionLocal, unidad_de_trabajo
from tests.integration.conftest import asignar_docente_a_materia
from tests.integration.inc3.test_finalizar_revision_api_integration import (
    _cargar_opcion_multiple,
    _crear_actividad,
    _crear_estudiante,
    _crear_materia,
    _iniciar_evaluacion,
)
from tests.integration.inc6._helpers import (
    crear_estudiante,
    headers_de,
    iniciar_sesion,
    mostrar_opciones,
    pregunta_actual_de,
    preparar_sesion,
    unirse_a_sesion,
)

pytestmark = pytest.mark.historia("US-ADJ-70")

scenarios("../../features/transversal/US-ADJ-70-servidor-y-opcion-fuera-de-rango.feature")

TABLAS = (
    "events",
    "distribucion_por_pregunta",
    "ranking_por_sesion",
    "pregunta_plantilla",
    "banco",
    "comision_docentes",
    "estudiante",
    "comision",
    "materia",
    "administrador",
    "docente",
    "usuario",
)


def run_async(coro):
    """pytest-bdd no soporta step functions async def — ver ADR-018."""
    return asyncio.run(coro)


async def _limpiar_tablas() -> None:
    async with SessionLocal() as session:
        for tabla in TABLAS:
            await session.execute(text(f"DELETE FROM {tabla}"))
        await session.commit()


@pytest.fixture(autouse=True)
def limpiar_tablas():
    run_async(_limpiar_tablas())
    yield
    run_async(_limpiar_tablas())


@pytest.fixture
def context():
    return {}


def _cliente() -> AsyncClient:
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


async def _enviar(ruta: str, headers: dict, pregunta_id: str, contenido: dict) -> Any:
    async with _cliente() as client:
        return await client.post(
            ruta, json={"pregunta_id": pregunta_id, "contenido": contenido}, headers=headers
        )


async def _evaluacion_de_opcion_multiple(context: dict) -> None:
    docente = headers_de(uuid.uuid4(), TipoPerfil.DOCENTE)
    admin = headers_de(uuid.uuid4(), TipoPerfil.ADMINISTRADOR)
    async with unidad_de_trabajo() as session:
        _, estudiante = await _crear_estudiante(session)
    async with _cliente() as client:
        materia_id, banco_id = await _crear_materia(client, admin)
        await asignar_docente_a_materia(materia_id, docente)
        pregunta_id, _ = await _cargar_opcion_multiple(client, docente, banco_id)
        apertura = datetime.now(UTC) - timedelta(days=1)
        actividad = await _crear_actividad(
            client, docente, materia_id, 1, apertura, apertura + timedelta(days=7)
        )
        evaluacion = await _iniciar_evaluacion(client, estudiante, actividad)
    context.update(
        ruta=f"/evaluaciones/{evaluacion['id']}/respuestas",
        evaluacion_id=evaluacion["id"],
        pregunta_id=pregunta_id,
        headers=estudiante,
    )


async def _sesion_de_opcion_multiple(context: dict) -> None:
    sesion_id, comision_id = await preparar_sesion(opcion_multiple=True)
    await iniciar_sesion(sesion_id)
    await mostrar_opciones(sesion_id)
    estudiante_id, headers = await crear_estudiante(comision_id)
    await unirse_a_sesion(sesion_id, headers)
    context.update(
        ruta=f"/sesiones-en-vivo/{sesion_id}/responder",
        sesion_id=sesion_id,
        estudiante_id=estudiante_id,
        pregunta_id=await pregunta_actual_de(sesion_id),
        headers=headers,
    )


def _responder(context: dict, indice: int) -> None:
    context["respuesta"] = run_async(
        _enviar(
            context["ruta"], context["headers"], context["pregunta_id"], {"opcion_indice": indice}
        )
    )


async def _filas(consulta: str, **parametros: Any) -> list:
    async with SessionLocal() as session:
        return (await session.execute(text(consulta), parametros)).all()


async def _pedir(ruta: str) -> Any:
    transporte = ASGITransport(app=crear_servidor(DIRECTORIO_FRONTEND))
    async with AsyncClient(transport=transporte, base_url="http://test") as client:
        return await client.get(ruta)


@given("el servidor de despliegue")
def servidor_de_despliegue():
    """El servidor se arma en cada pedido con `crear_servidor`."""


@when(parsers.parse("se pide {ruta}"))
def se_pide(context, ruta):
    context["respuesta"] = run_async(_pedir(ruta))


@given("una evaluación en curso cuya pregunta actual es de opción múltiple")
def evaluacion_en_curso(context):
    run_async(_evaluacion_de_opcion_multiple(context))


@given("una sesión en vivo con las opciones de una pregunta de opción múltiple a la vista")
def sesion_en_vivo(context):
    run_async(_sesion_de_opcion_multiple(context))


@when("el estudiante responde con un índice de opción de 51 cifras")
def indice_imposible(context):
    _responder(context, 10**50)


@when(parsers.parse("el estudiante responde con el índice de opción {indice:d}"))
def responde_con_indice(context, indice):
    _responder(context, indice)


@then(parsers.parse("recibe {codigo:d}"))
def recibe(context, codigo):
    assert context["respuesta"].status_code == codigo, context["respuesta"].text


@then("la respuesta no se registra")
def no_se_registra(context):
    filas = run_async(
        _filas(
            "SELECT 1 FROM events WHERE event_type = 'RespuestaRegistrada' "
            "OR event_type = 'RespuestaEnVivoRegistrada'"
        )
    )
    assert filas == []


@then("sus intentos disponibles no cambian")
def intentos_intactos(context):
    """La actividad permite un solo intento: todavía puede usarlo."""
    _responder(context, 1)
    assert context["respuesta"].status_code == 201, context["respuesta"].text
    assert context["respuesta"].json()["numero_intento"] == 1


@then("el histograma y su puntaje no cambian")
def sin_cambios_en_vivo(context):
    sesion = context["sesion_id"]
    distribucion = run_async(
        _filas("SELECT * FROM distribucion_por_pregunta WHERE sesion_id = :s", s=sesion)
    )
    puntajes = run_async(
        _filas(
            "SELECT puntaje_acumulado FROM ranking_por_sesion "
            "WHERE sesion_id = :s AND estudiante_id = :e",
            s=sesion,
            e=context["estudiante_id"],
        )
    )
    assert distribucion == []
    assert [fila.puntaje_acumulado for fila in puntajes] == [0]


@then("la respuesta se registra como incorrecta")
def registrada_como_incorrecta(context):
    assert context["respuesta"].status_code == 201, context["respuesta"].text
    [fila] = run_async(
        _filas(
            "SELECT payload FROM events "
            "WHERE aggregate_id = :id AND event_type = 'RespuestaRegistrada'",
            id=context["evaluacion_id"],
        )
    )
    assert fila.payload["es_correcta"] is False
