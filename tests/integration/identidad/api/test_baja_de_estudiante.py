"""Bajas simultáneas del mismo inscripto (`US-13.3.1`, criterio 8)."""

from __future__ import annotations

import asyncio
import uuid

import pytest

from src.shared.entities.tipo_perfil import TipoPerfil
from tests.integration.identidad.api._apoyo_de_alta_y_baja import (
    CLAVE,
    contar,
    crear_aula,
    limpiar_todo,
    pedir,
)
from tests.integration.inc6._helpers import headers_de

pytestmark = pytest.mark.historia("US-13.3.1")


@pytest.fixture(autouse=True)
async def base_limpia():
    await limpiar_todo()
    yield
    await limpiar_todo()


async def test_dos_bajas_a_la_vez_dejan_una_sola_registrada() -> None:
    aula = await crear_aula()
    cuerpo = {"nombre": "Est", "email": f"e.{uuid.uuid4()}@fiuner.edu.ar", "password": CLAVE}
    creado = await pedir("POST", "/identidad/autoregistro/estudiante", json=cuerpo)
    estudiante = creado.json()["id"]
    anotado = await pedir(
        "POST",
        "/identidad/estudiante/inscripciones",
        headers_de(uuid.UUID(estudiante), TipoPerfil.ESTUDIANTE),
        json={"comision_id": aula.comision_id},
    )
    assert anotado.status_code == 201, anotado.text

    ruta = f"/comisiones/{aula.comision_id}/estudiantes/{estudiante}"
    respuestas = await asyncio.gather(
        pedir("DELETE", ruta, aula.docente), pedir("DELETE", ruta, aula.admin)
    )

    assert sorted(r.status_code for r in respuestas) == [204, 409]
    assert await contar("inscripcion", "estado = 'de_baja'") == 1
