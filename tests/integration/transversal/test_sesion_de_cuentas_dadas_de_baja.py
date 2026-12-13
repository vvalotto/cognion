"""La baja de una cuenta corta la sesión en el siguiente pedido (`US-RT-08`, `TRA-PR-01`)."""

from __future__ import annotations

import asyncio
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import text

from src.shared.frameworks.db import unidad_de_trabajo
from tests._cuentas_de_prueba import cuentas_reales
from tests.integration.identidad.api._apoyo_de_alta_y_baja import (
    crear_aula,
    limpiar_todo,
    pedir,
)

pytestmark = pytest.mark.historia("US-RT-08")


def correr(coro):
    """Corre una corrutina en su propio event loop (la base usa `NullPool` en los tests)."""
    return asyncio.run(coro)


async def _con_aula():
    await limpiar_todo()
    return await crear_aula()


def test_una_cuenta_dada_de_baja_pierde_la_sesion_en_el_siguiente_pedido():
    aula = correr(_con_aula())
    with cuentas_reales():
        antes = correr(pedir("GET", "/materias", aula.docente))
        correr(pedir("DELETE", f"/usuarios/{aula.docente_id}", aula.admin))
        despues = correr(pedir("GET", "/materias", aula.docente))

    assert antes.status_code == 200
    assert despues.status_code == 401


def test_un_bloqueo_temporal_no_corta_la_sesion_abierta():
    aula = correr(_con_aula())

    async def bloquear() -> None:
        async with unidad_de_trabajo() as session:
            await session.execute(
                text(
                    "UPDATE usuario SET bloqueada = TRUE, bloqueada_hasta = :hasta WHERE id = :id"
                ),
                {"id": aula.docente_id, "hasta": datetime.now(UTC) + timedelta(minutes=15)},
            )

    correr(bloquear())
    with cuentas_reales():
        respuesta = correr(pedir("GET", "/materias", aula.docente))

    assert respuesta.status_code == 200


def test_una_cuenta_activa_sigue_entrando():
    aula = correr(_con_aula())
    with cuentas_reales():
        respuesta = correr(pedir("GET", "/materias", aula.docente))

    assert respuesta.status_code == 200
    assert uuid.UUID(aula.comision_id)


def _docente_de_una_sesion() -> tuple[str, str]:
    """Una sesión en vivo con su docente real: devuelve el id de la sesión y el token del docente."""
    from tests.integration.inc6._helpers import headers_docente_de_sesion, preparar_sesion

    async def preparar() -> tuple[str, str]:
        sesion_id, _ = await preparar_sesion(opcion_multiple=True)
        headers = await headers_docente_de_sesion(sesion_id)
        return sesion_id, headers["Authorization"].split()[1]

    return correr(preparar())


def _dar_de_baja_la_cuenta_de(token: str) -> None:
    from src.shared.frameworks.security.jwt_pyjwt import PyJWTIssuer

    usuario_id = PyJWTIssuer().verificar(token).usuario_id

    async def deshabilitar() -> None:
        async with unidad_de_trabajo() as session:
            await session.execute(
                text("UPDATE usuario SET deshabilitada = TRUE WHERE id = :id"), {"id": usuario_id}
            )

    correr(deshabilitar())


def test_una_cuenta_dada_de_baja_no_entra_al_canal_en_vivo():
    from fastapi.testclient import TestClient
    from starlette.websockets import WebSocketDisconnect

    from src.app import app

    sesion_id, token = _docente_de_una_sesion()
    _dar_de_baja_la_cuenta_de(token)

    with cuentas_reales(), TestClient(app) as client:
        with pytest.raises(WebSocketDisconnect) as error:
            with client.websocket_connect(f"/sesiones-en-vivo/{sesion_id}/canal?token={token}"):
                pass

    assert error.value.code == 1008


def test_una_cuenta_activa_entra_al_canal_en_vivo():
    from fastapi.testclient import TestClient

    from src.app import app

    sesion_id, token = _docente_de_una_sesion()

    with cuentas_reales(), TestClient(app) as client:
        with client.websocket_connect(f"/sesiones-en-vivo/{sesion_id}/canal?token={token}"):
            pass
