"""Editar, activar y eliminar cuentas y comisiones, de punta a punta (`IDE-PR-09`, `US-RT-05`).

`IDE-AA-04`: ningún test ejecutaba estos cinco casos de uso. Usa la API real y PostgreSQL.
Requiere una base descartable (`DATABASE_URL` inline).
"""

from __future__ import annotations

import uuid

import pytest

from tests.integration.identidad.api._apoyo_de_alta_y_baja import (
    CLAVE,
    contar,
    crear_aula,
    dar_de_baja,
    invitar,
    limpiar_todo,
    pedir,
)


@pytest.fixture(autouse=True)
async def base_limpia():
    await limpiar_todo()
    yield
    await limpiar_todo()


async def _crear_cuenta(admin: dict[str, str], perfil: str = "docente", email: str | None = None):
    respuesta = await pedir(
        "POST",
        "/usuarios",
        admin,
        json={
            "nombre": "Persona",
            "email": email or f"p.{uuid.uuid4()}@fiuner.edu.ar",
            "password": CLAVE,
            "perfil": perfil,
        },
    )
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()


class TestEditarCuenta:
    async def test_corrige_nombre_y_correo(self):
        aula = await crear_aula()
        cuenta = await _crear_cuenta(aula.admin)
        nuevo = f"nuevo.{uuid.uuid4()}@fiuner.edu.ar"

        respuesta = await pedir(
            "PATCH",
            f"/usuarios/{cuenta['id']}",
            aula.admin,
            json={"nombre": "Otro nombre", "email": nuevo},
        )

        assert respuesta.status_code == 200, respuesta.text
        assert respuesta.json()["nombre"] == "Otro nombre"
        assert respuesta.json()["email"] == nuevo.lower()

    async def test_una_cuenta_inexistente_es_404(self):
        aula = await crear_aula()

        respuesta = await pedir(
            "PATCH",
            f"/usuarios/{uuid.uuid4()}",
            aula.admin,
            json={"nombre": "X", "email": "x@fiuner.edu.ar"},
        )

        assert respuesta.status_code == 404

    async def test_un_correo_de_otra_cuenta_es_409(self):
        aula = await crear_aula()
        ocupado = await _crear_cuenta(aula.admin)
        cuenta = await _crear_cuenta(aula.admin)

        respuesta = await pedir(
            "PATCH",
            f"/usuarios/{cuenta['id']}",
            aula.admin,
            json={"nombre": "Persona", "email": ocupado["email"]},
        )

        assert respuesta.status_code == 409


class TestEliminarYActivarCuenta:
    async def test_un_docente_sin_comisiones_se_borra(self):
        aula = await crear_aula()
        cuenta = await _crear_cuenta(aula.admin)

        respuesta = await pedir("DELETE", f"/usuarios/{cuenta['id']}", aula.admin)

        assert respuesta.status_code == 204
        assert await contar("usuario", "id = :id", id=cuenta["id"]) == 0

    async def test_un_docente_con_comision_queda_deshabilitado_y_se_reactiva(self):
        aula = await crear_aula()

        baja = await pedir("DELETE", f"/usuarios/{aula.docente_id}", aula.admin)
        alta = await pedir("POST", f"/usuarios/{aula.docente_id}/activar", aula.admin)

        assert baja.status_code == 200 and baja.json()["deshabilitada"] is True
        assert alta.status_code == 200 and alta.json()["deshabilitada"] is False

    async def test_cuentas_inexistentes_son_404(self):
        aula = await crear_aula()
        inexistente = uuid.uuid4()

        borrar = await pedir("DELETE", f"/usuarios/{inexistente}", aula.admin)
        activar = await pedir("POST", f"/usuarios/{inexistente}/activar", aula.admin)

        assert (borrar.status_code, activar.status_code) == (404, 404)


class TestEditarYActivarComision:
    async def test_corrige_el_horario(self):
        aula = await crear_aula()

        respuesta = await pedir(
            "PATCH", f"/comisiones/{aula.comision_id}", aula.admin, json={"horario": "ma 8-10"}
        )

        assert respuesta.status_code == 200, respuesta.text
        assert respuesta.json()["horario"] == "ma 8-10"

    async def test_una_comision_inexistente_es_404(self):
        aula = await crear_aula()
        inexistente = uuid.uuid4()

        editar = await pedir(
            "PATCH", f"/comisiones/{inexistente}", aula.admin, json={"horario": "ma 8-10"}
        )
        activar = await pedir("POST", f"/comisiones/{inexistente}/activar", aula.admin)
        borrar = await pedir("DELETE", f"/comisiones/{inexistente}", aula.admin)

        assert (editar.status_code, activar.status_code, borrar.status_code) == (404, 404, 404)

    async def test_una_comision_de_baja_se_reactiva_y_vuelve_a_admitir(self):
        aula = await crear_aula()
        await dar_de_baja(aula.comision_id)

        activar = await pedir("POST", f"/comisiones/{aula.comision_id}/activar", aula.admin)
        invitacion = await invitar(aula)

        assert activar.status_code == 200 and activar.json()["activa"] is True
        assert invitacion["token"]

    async def test_la_invitacion_emitida_antes_de_la_baja_sirve_al_reactivar(self):
        aula = await crear_aula()
        invitacion = await invitar(aula)
        await dar_de_baja(aula.comision_id)
        await pedir("POST", f"/comisiones/{aula.comision_id}/activar", aula.admin)

        registro = await pedir(
            "POST",
            "/identidad/registro",
            json={
                "token": invitacion["token"],
                "nombre": "Ana",
                "email": f"a.{uuid.uuid4()}@fiuner.edu.ar",
                "password": CLAVE,
            },
        )

        assert registro.status_code == 201, registro.text
