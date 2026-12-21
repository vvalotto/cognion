"""Bajas que miran lo que usa la comisión, de punta a punta (`US-RT-05`).

Reproduce `APP-DI-01` y `APP-DI-02`; las altas por invitación se retiraron en `US-13.3.4`.
Usa la API real y PostgreSQL. Requiere una base descartable (`DATABASE_URL` inline).
"""

from __future__ import annotations

import pytest

from tests.integration.identidad.api._apoyo_de_alta_y_baja import (
    admin_suelto,
    contar,
    crear_aula,
    limpiar_todo,
    pedir,
    sin_estudiantes,
    sin_sesiones,
)
from tests.step_defs.actividad_evaluativa._eliminacion_api import crear_actividad, preparar_aula


@pytest.fixture(autouse=True)
async def base_limpia():
    await limpiar_todo()
    yield
    await limpiar_todo()


def _codigo(respuesta) -> str:
    return respuesta.json()["detail"]["codigo"]


class TestBajaDeComision:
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
