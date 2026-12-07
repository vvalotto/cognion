"""Parámetros del cálculo por comisión contra Postgres (`US-MF-04c`).

Requiere una base descartable (`DATABASE_URL` inline).
"""

from __future__ import annotations

import asyncio
import uuid
from collections.abc import AsyncIterator

import pytest
from sqlalchemy import text

from src.shared.frameworks.db import SessionLocal
from tests.integration.analytics._resultado_final import (
    comision_con_docente,
    cuerpo_de_parametros,
    pedir,
    ruta_parametros,
    vaciar,
)

pytestmark = pytest.mark.historia("US-MF-04c")


@pytest.fixture(autouse=True)
async def base_sin_historia() -> AsyncIterator[None]:
    """Sin parámetros guardados antes y después de cada test."""
    await vaciar()
    yield
    await vaciar()


async def _filas() -> list[tuple[uuid.UUID, str, bool]]:
    consulta = (
        "SELECT actualizado_por, peso_evaluaciones::text, no_realizada_cuenta_cero "
        "FROM parametros_de_calculo"
    )
    async with SessionLocal() as sesion:
        return [tuple(fila) for fila in await sesion.execute(text(consulta))]


async def test_guardar_dos_veces_deja_una_sola_fila_con_lo_ultimo() -> None:
    comision_id, _, docente = await comision_con_docente()
    ruta = ruta_parametros(comision_id)

    await pedir("PUT", ruta, docente, cuerpo_de_parametros(0.7, False))
    segunda = await pedir("PUT", ruta, docente, cuerpo_de_parametros(0.25))
    consulta = await pedir("GET", ruta, docente)

    assert segunda.status_code == 200, segunda.text
    assert consulta.json() == cuerpo_de_parametros(0.25)
    ((_, peso, cuenta_cero),) = await _filas()
    assert (peso, cuenta_cero) == ("0.25", True)


async def test_dos_guardados_a_la_vez_no_fallan() -> None:
    comision_id, _, docente = await comision_con_docente()
    ruta = ruta_parametros(comision_id)

    respuestas = await asyncio.gather(
        *(pedir("PUT", ruta, docente, cuerpo_de_parametros(n / 10)) for n in range(1, 5))
    )

    assert [r.status_code for r in respuestas] == [200] * 4
    assert len(await _filas()) == 1


@pytest.mark.parametrize("peso", ["NaN", "Infinity", "abc", None])
async def test_un_peso_que_no_es_un_numero_se_rechaza(peso: str | None) -> None:
    comision_id, _, docente = await comision_con_docente()

    respuesta = await pedir(
        "PUT",
        ruta_parametros(comision_id),
        docente,
        {"peso_evaluaciones": peso, "no_realizada_cuenta_cero": True},
    )

    assert respuesta.status_code == 422, respuesta.text
    assert await _filas() == []
