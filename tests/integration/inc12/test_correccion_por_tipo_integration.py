"""Caracterización de la corrección por tipo de pregunta (`US-12.3.3`, `DM-05`).

Escrito con el código anterior al cambio: fija, para los dos tipos, la corrección, la respuesta correcta, las
opciones y las claves del histograma que viajan en el cierre de una pregunta en vivo. La revisión de período
abierto ya la fija `tests/integration/inc3/test_finalizar_revision_api_integration.py`.

Requiere una base descartable (`DATABASE_URL` inline).
"""

from __future__ import annotations

from typing import Any

import pytest
from fastapi.testclient import TestClient
from httpx import ASGITransport, AsyncClient

from src.app import app
from tests.integration.inc6._helpers import (
    correr,
    crear_estudiante,
    headers_docente_de_sesion,
    iniciar_sesion,
    mostrar_opciones,
    pregunta_actual_de,
    preparar_sesion,
    unirse_a_sesion,
)


async def _responder(sesion_id: str, comision_id: str, contenido: dict) -> bool:
    _, headers = await crear_estudiante(comision_id)
    await unirse_a_sesion(sesion_id, headers)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        respuesta = await client.post(
            f"/sesiones-en-vivo/{sesion_id}/responder",
            json={"pregunta_id": await pregunta_actual_de(sesion_id), "contenido": contenido},
            headers=headers,
        )
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()["es_correcta"]


async def _sesion_con_opciones(opcion_multiple: bool) -> tuple[str, str]:
    sesion_id, comision_id = await preparar_sesion(opcion_multiple=opcion_multiple)
    await iniciar_sesion(sesion_id)
    await mostrar_opciones(sesion_id)
    return sesion_id, comision_id


def _cerrar_y_recibir(sesion_id: str) -> dict[str, Any]:
    docente = correr(headers_docente_de_sesion(sesion_id))
    token = docente["Authorization"].split()[1]
    with TestClient(app) as client:
        with client.websocket_connect(f"/sesiones-en-vivo/{sesion_id}/canal?token={token}") as ws:
            respuesta = client.post(
                f"/sesiones-en-vivo/{sesion_id}/cerrar-pregunta", headers=docente
            )
            assert respuesta.status_code == 200, respuesta.text
            return ws.receive_json()


@pytest.mark.parametrize(
    ("opcion_multiple", "correcta", "incorrecta", "opciones", "claves"),
    [
        (True, {"opcion_indice": 1}, {"opcion_indice": 0}, ["A", "B", "C", "D"], ["0", "1"]),
        (False, {"valor": True}, {"valor": False}, None, ["falso", "verdadero"]),
    ],
)
def test_correccion_respuesta_correcta_e_histograma(
    opcion_multiple: bool,
    correcta: dict,
    incorrecta: dict,
    opciones: list[str] | None,
    claves: list[str],
) -> None:
    sesion_id, comision_id = correr(_sesion_con_opciones(opcion_multiple))

    assert correr(_responder(sesion_id, comision_id, correcta)) is True
    assert correr(_responder(sesion_id, comision_id, incorrecta)) is False
    mensaje = _cerrar_y_recibir(sesion_id)

    assert mensaje["respuesta_correcta"]["contenido"] == correcta
    assert mensaje["respuesta_correcta"]["opciones"] == opciones
    assert sorted(d["opcion"] for d in mensaje["distribucion"]) == claves
    assert {d["cantidad"] for d in mensaje["distribucion"]} == {1}
