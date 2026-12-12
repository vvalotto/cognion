"""`US-RT-07` contra la API y la base: editar un verdadero/falso exige su respuesta (`BAN-DI-02`)."""

from __future__ import annotations

import uuid

import pytest
from httpx import ASGITransport, AsyncClient

from src.app import app
from tests.integration.conftest import asignar_docente_a_materia

pytestmark = pytest.mark.historia("US-RT-07")


async def _pedir(metodo: str, ruta: str, headers: dict[str, str], **kwargs):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        return await client.request(metodo, ruta, headers=headers, **kwargs)


async def _pregunta_vf(admin_headers, docente_headers, respuesta: bool = True) -> dict:
    """Una materia con un docente asignado y una pregunta de verdadero/falso cargada."""
    materia = await _pedir(
        "POST", "/materias", admin_headers, json={"nombre": f"Astronomía {uuid.uuid4()}"}
    )
    assert materia.status_code == 201, materia.text
    await asignar_docente_a_materia(materia.json()["id"], docente_headers)
    creada = await _pedir(
        "POST",
        "/preguntas/verdadero-falso",
        docente_headers,
        json={
            "banco_id": materia.json()["banco_id"],
            "texto": "El sol es una estrella.",
            "respuesta_correcta": respuesta,
            "unidad_tematica": "Unidad 1",
            "tema": "Astronomía",
            "dificultad": "medio",
            "importancia": "alto",
        },
    )
    assert creada.status_code == 201, creada.text
    return {**creada.json(), "banco_id": materia.json()["banco_id"]}


def _edicion(pregunta: dict, **cambios) -> dict:
    base = {
        "texto": pregunta["texto"],
        "unidad_tematica": pregunta["unidad_tematica"],
        "tema": pregunta["tema"],
        "dificultad": pregunta["dificultad"],
        "importancia": pregunta["importancia"],
    }
    return {**base, **cambios}


async def _activas(pregunta: dict, headers) -> list[dict]:
    listado = await _pedir("GET", f"/bancos/{pregunta['banco_id']}/preguntas", headers)
    assert listado.status_code == 200, listado.text
    return listado.json()["preguntas"]


async def test_editar_el_texto_sin_la_respuesta_se_rechaza_y_no_la_pasa_a_falso(
    admin_headers, docente_headers
):
    """Reproduce `BAN-DI-02`: contra `v1.2.1` respondía 200 con `respuesta_correcta: false`."""
    pregunta = await _pregunta_vf(admin_headers, docente_headers, respuesta=True)

    respuesta = await _pedir(
        "PUT",
        f"/preguntas/{pregunta['id']}",
        docente_headers,
        json=_edicion(pregunta, texto="El sol es una estrella grande."),
    )

    assert respuesta.status_code == 422, respuesta.text
    assert "respuesta correcta" in respuesta.text
    activas = await _activas(pregunta, docente_headers)
    assert [(p["id"], p["respuesta_correcta"]) for p in activas] == [(pregunta["id"], True)]


async def test_la_respuesta_nula_tambien_se_rechaza(admin_headers, docente_headers):
    pregunta = await _pregunta_vf(admin_headers, docente_headers)

    respuesta = await _pedir(
        "PUT",
        f"/preguntas/{pregunta['id']}",
        docente_headers,
        json=_edicion(pregunta, respuesta_correcta=None),
    )

    assert respuesta.status_code == 422, respuesta.text


async def test_editar_mandando_la_respuesta_crea_la_version_con_ella(
    admin_headers, docente_headers
):
    pregunta = await _pregunta_vf(admin_headers, docente_headers, respuesta=True)

    respuesta = await _pedir(
        "PUT",
        f"/preguntas/{pregunta['id']}",
        docente_headers,
        json=_edicion(pregunta, texto="El sol es una estrella grande.", respuesta_correcta=True),
    )

    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["id"] != pregunta["id"]
    assert respuesta.json()["respuesta_correcta"] is True


async def test_cambiar_la_respuesta_a_falso_a_proposito(admin_headers, docente_headers):
    pregunta = await _pregunta_vf(admin_headers, docente_headers, respuesta=True)

    respuesta = await _pedir(
        "PUT",
        f"/preguntas/{pregunta['id']}",
        docente_headers,
        json=_edicion(pregunta, respuesta_correcta=False),
    )

    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["respuesta_correcta"] is False
