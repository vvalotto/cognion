"""`US-RT-07` contra la API y la base: renombrar, reactivar y eliminar materias (`BAN-AA-04`)."""

from __future__ import annotations

import uuid

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text

from src.app import app
from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.conftest import asignar_docente_a_materia

pytestmark = pytest.mark.historia("US-RT-07")


async def _pedir(metodo: str, ruta: str, headers: dict[str, str], **kwargs):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        return await client.request(metodo, ruta, headers=headers, **kwargs)


async def _crear(admin_headers, nombre: str | None = None) -> dict:
    creada = await _pedir(
        "POST", "/materias", admin_headers, json={"nombre": nombre or f"Materia {uuid.uuid4()}"}
    )
    assert creada.status_code == 201, creada.text
    return creada.json()


async def _listada(materia_id: str, headers, inactivas: bool = False) -> dict | None:
    listado = await _pedir("GET", f"/materias?incluir_inactivas={str(inactivas).lower()}", headers)
    assert listado.status_code == 200, listado.text
    return next((m for m in listado.json() if m["id"] == materia_id), None)


async def _contar(tabla: str, columna: str, valor: str) -> int:
    async with unidad_de_trabajo() as session:
        fila = await session.execute(
            text(f"SELECT count(*) FROM {tabla} WHERE {columna} = :v"), {"v": valor}
        )
        return fila.scalar_one()


async def _con_pregunta(admin_headers, docente_headers) -> dict:
    materia = await _crear(admin_headers)
    await asignar_docente_a_materia(materia["id"], docente_headers)
    cargada = await _pedir(
        "POST",
        "/preguntas/verdadero-falso",
        docente_headers,
        json={
            "banco_id": materia["banco_id"],
            "texto": "El sol es una estrella.",
            "respuesta_correcta": True,
            "unidad_tematica": "Unidad 1",
            "tema": "Astronomía",
            "dificultad": "medio",
            "importancia": "alto",
        },
    )
    assert cargada.status_code == 201, cargada.text
    return materia


class TestRenombrar:
    async def test_el_nombre_nuevo_queda_guardado(self, admin_headers):
        materia = await _crear(admin_headers)
        nuevo = f"Renombrada {uuid.uuid4()}"

        respuesta = await _pedir(
            "PATCH", f"/materias/{materia['id']}", admin_headers, json={"nombre": nuevo}
        )

        assert respuesta.status_code == 200, respuesta.text
        assert respuesta.json()["nombre"] == nuevo
        assert (await _listada(materia["id"], admin_headers))["nombre"] == nuevo

    async def test_el_nombre_de_otra_materia_da_409_y_no_cambia(self, admin_headers):
        una = await _crear(admin_headers)
        otra = await _crear(admin_headers)

        respuesta = await _pedir(
            "PATCH", f"/materias/{una['id']}", admin_headers, json={"nombre": otra["nombre"]}
        )

        assert respuesta.status_code == 409, respuesta.text
        assert (await _listada(una["id"], admin_headers))["nombre"] == una["nombre"]

    async def test_repetir_el_propio_nombre_es_valido(self, admin_headers):
        materia = await _crear(admin_headers)

        respuesta = await _pedir(
            "PATCH", f"/materias/{materia['id']}", admin_headers, json={"nombre": materia["nombre"]}
        )

        assert respuesta.status_code == 200, respuesta.text

    async def test_una_materia_inexistente_da_404(self, admin_headers):
        respuesta = await _pedir(
            "PATCH", f"/materias/{uuid.uuid4()}", admin_headers, json={"nombre": "Nada"}
        )

        assert respuesta.status_code == 404

    async def test_un_docente_recibe_403(self, admin_headers, docente_headers):
        materia = await _crear(admin_headers)

        respuesta = await _pedir(
            "PATCH", f"/materias/{materia['id']}", docente_headers, json={"nombre": "Otro"}
        )

        assert respuesta.status_code == 403


class TestReactivar:
    async def test_una_materia_deshabilitada_vuelve_a_los_listados(
        self, admin_headers, docente_headers
    ):
        materia = await _con_pregunta(admin_headers, docente_headers)
        baja = await _pedir("DELETE", f"/materias/{materia['id']}", admin_headers)
        assert baja.status_code == 200 and baja.json()["activa"] is False
        assert await _listada(materia["id"], admin_headers) is None

        respuesta = await _pedir("POST", f"/materias/{materia['id']}/activar", admin_headers)

        assert respuesta.status_code == 200, respuesta.text
        assert respuesta.json()["activa"] is True
        assert (await _listada(materia["id"], admin_headers)) is not None

    async def test_una_materia_inexistente_da_404(self, admin_headers):
        respuesta = await _pedir("POST", f"/materias/{uuid.uuid4()}/activar", admin_headers)

        assert respuesta.status_code == 404

    async def test_un_docente_recibe_403(self, admin_headers, docente_headers):
        materia = await _crear(admin_headers)

        respuesta = await _pedir("POST", f"/materias/{materia['id']}/activar", docente_headers)

        assert respuesta.status_code == 403


class TestEliminar:
    async def test_sin_preguntas_ni_comisiones_se_borra_con_su_banco(self, admin_headers):
        materia = await _crear(admin_headers)

        respuesta = await _pedir("DELETE", f"/materias/{materia['id']}", admin_headers)

        assert respuesta.status_code == 204, respuesta.text
        assert await _contar("materia", "id", materia["id"]) == 0
        assert await _contar("banco", "materia_id", materia["id"]) == 0

    async def test_con_preguntas_queda_deshabilitada_y_conserva_sus_datos(
        self, admin_headers, docente_headers
    ):
        materia = await _con_pregunta(admin_headers, docente_headers)

        respuesta = await _pedir("DELETE", f"/materias/{materia['id']}", admin_headers)

        assert respuesta.status_code == 200, respuesta.text
        assert respuesta.json()["activa"] is False
        assert await _contar("materia", "id", materia["id"]) == 1
        assert await _contar("banco", "materia_id", materia["id"]) == 1
        assert await _contar("pregunta_plantilla", "banco_id", materia["banco_id"]) == 1

    async def test_con_una_comision_y_sin_preguntas_tambien_queda_deshabilitada(
        self, admin_headers, docente_headers
    ):
        materia = await _crear(admin_headers)
        await asignar_docente_a_materia(materia["id"], docente_headers)  # crea una comisión

        respuesta = await _pedir("DELETE", f"/materias/{materia['id']}", admin_headers)

        assert respuesta.status_code == 200, respuesta.text
        assert respuesta.json()["activa"] is False
        assert await _contar("materia", "id", materia["id"]) == 1

    async def test_una_materia_inexistente_da_404(self, admin_headers):
        respuesta = await _pedir("DELETE", f"/materias/{uuid.uuid4()}", admin_headers)

        assert respuesta.status_code == 404

    async def test_un_docente_recibe_403_y_la_materia_sigue(self, admin_headers, docente_headers):
        materia = await _crear(admin_headers)

        respuesta = await _pedir("DELETE", f"/materias/{materia['id']}", docente_headers)

        assert respuesta.status_code == 403
        assert await _contar("materia", "id", materia["id"]) == 1
