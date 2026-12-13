"""Altas y bajas que miran lo que usa la comisión, de punta a punta (`US-RT-05`).

Reproduce `IDE-DI-02`, `IDE-DI-03`, `IDE-DI-05`, `IDE-DI-06`, `APP-DI-01` y `APP-DI-02`.
Usa la API real y PostgreSQL. Requiere una base descartable (`DATABASE_URL` inline).
"""

from __future__ import annotations

import uuid

import pytest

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
from tests.step_defs.actividad_evaluativa._eliminacion_api import crear_actividad, preparar_aula


@pytest.fixture(autouse=True)
async def base_limpia():
    await limpiar_todo()
    yield
    await limpiar_todo()


async def _autoregistrar(comision_id: str):
    return await pedir(
        "POST",
        "/identidad/autoregistro/estudiante",
        json={
            "nombre": "Estudiante",
            "email": f"e.{uuid.uuid4()}@fiuner.edu.ar",
            "password": CLAVE,
            "comision_id": comision_id,
        },
    )


def _codigo(respuesta) -> str:
    return respuesta.json()["detail"]["codigo"]


class TestUnaSolaReglaDeAlta:
    async def test_el_autoregistro_en_una_comision_de_baja_se_rechaza(self):
        aula = await crear_aula()
        await dar_de_baja(aula.comision_id)

        respuesta = await _autoregistrar(aula.comision_id)

        assert respuesta.status_code == 422
        assert _codigo(respuesta) == "comision_deshabilitada"
        assert await contar("estudiante") == 0

    async def test_una_invitacion_anterior_al_cierre_ya_no_sirve(self):
        aula = await crear_aula()
        invitacion = await invitar(aula)
        cierre = await pedir("POST", f"/comisiones/{aula.comision_id}/cerrar", aula.docente)
        assert cierre.status_code == 200, cierre.text

        respuesta = await registrar(invitacion["token"])

        assert respuesta.status_code == 422
        assert _codigo(respuesta) == "comision_cerrada"
        assert await contar("estudiante") == 0
        assert await contar("invitacion", "usada_en IS NOT NULL") == 0

    async def test_una_invitacion_de_una_comision_de_baja_ya_no_sirve(self):
        aula = await crear_aula()
        invitacion = await invitar(aula)
        await dar_de_baja(aula.comision_id)

        respuesta = await registrar(invitacion["token"])

        assert respuesta.status_code == 422
        assert _codigo(respuesta) == "comision_deshabilitada"
        assert await contar("estudiante") == 0

    async def test_no_se_generan_invitaciones_en_una_comision_de_baja(self):
        aula = await crear_aula()
        await dar_de_baja(aula.comision_id)

        individual = await pedir(
            "POST",
            f"/comisiones/{aula.comision_id}/invitaciones",
            aula.docente,
            json={"docente_id": str(aula.docente_id)},
        )
        grupal = await pedir(
            "POST", f"/comisiones/{aula.comision_id}/invitaciones-grupales", aula.docente, json={}
        )

        assert (individual.status_code, _codigo(individual)) == (422, "comision_deshabilitada")
        assert (grupal.status_code, _codigo(grupal)) == (422, "comision_deshabilitada")


class TestInvitacionDeUnSoloUso:
    async def test_ocho_registros_simultaneos_crean_una_sola_cuenta(self):
        aula = await crear_aula()
        invitacion = await invitar(aula)

        respuestas = await registrar_juntos(invitacion["token"], 8)

        codigos = sorted(r.status_code for r in respuestas)
        assert codigos == [201] + [422] * 7, codigos
        assert {_codigo(r) for r in respuestas if r.status_code == 422} == {"invitacion_usada"}
        assert await contar("estudiante") == 1

    async def test_un_registro_rechazado_por_correo_no_gasta_la_invitacion(self):
        aula = await crear_aula()
        primera = await invitar(aula)
        segunda = await invitar(aula)
        ocupado = f"ocupado.{uuid.uuid4()}@fiuner.edu.ar"
        assert (await registrar(primera["token"], ocupado)).status_code == 201

        respuesta = await registrar(segunda["token"], ocupado)

        assert respuesta.status_code == 409
        assert await contar("invitacion", "usada_en IS NULL") == 1
        valida = await registrar(segunda["token"])
        assert valida.status_code == 201


class TestBajaDeComision:
    async def test_con_una_invitacion_pendiente_la_baja_es_logica(self):
        aula = await crear_aula()
        invitacion = await invitar(aula)

        respuesta = await pedir("DELETE", f"/comisiones/{aula.comision_id}", aula.admin)

        assert respuesta.status_code == 200, respuesta.text
        assert respuesta.json()["activa"] is False
        assert await contar("comision", "id = :id", id=aula.comision_id) == 1
        assert await contar("invitacion", "token = :t", t=invitacion["token"]) == 1

    async def test_con_una_sesion_en_vivo_la_baja_es_logica(self):
        aula = await preparar_aula()
        await sin_estudiantes()

        respuesta = await pedir("DELETE", f"/comisiones/{aula.comision_id}", admin_suelto())

        assert respuesta.status_code == 200, respuesta.text
        assert respuesta.json()["activa"] is False

    async def test_con_una_actividad_la_baja_es_logica(self):
        aula = await preparar_aula()
        await sin_estudiantes()
        await sin_sesiones()
        await crear_actividad(aula)

        respuesta = await pedir("DELETE", f"/comisiones/{aula.comision_id}", admin_suelto())

        assert respuesta.status_code == 200, respuesta.text
        assert respuesta.json()["activa"] is False

    async def test_sin_nada_que_la_use_se_borra(self):
        aula = await crear_aula()

        respuesta = await pedir("DELETE", f"/comisiones/{aula.comision_id}", aula.admin)

        assert respuesta.status_code == 204
        assert await contar("comision", "id = :id", id=aula.comision_id) == 0
