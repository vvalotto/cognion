"""Una materia dada de baja se consulta pero no admite contenido nuevo (`US-RT-10`, `BAN-DI-03`)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import text

from src.shared.frameworks.db import unidad_de_trabajo
from tests.step_defs.actividad_evaluativa._constancia_api import (
    Aula,
    limpiar,
    pedir,
    preparar_aula,
)

pytestmark = pytest.mark.historia("US-RT-10")


@pytest.fixture
async def aula_de_baja():
    """Un aula con banco y preguntas, cuya materia se da de baja después de armarla."""
    await limpiar()
    aula = await preparar_aula(preguntas=3)
    async with unidad_de_trabajo() as session:
        await session.execute(
            text("UPDATE materia SET activa = FALSE WHERE id = :id"), {"id": aula.materia_id}
        )
    yield aula
    await limpiar()


async def _banco_de(aula: Aula) -> str:
    async with unidad_de_trabajo() as session:
        fila = await session.execute(
            text("SELECT id FROM banco WHERE materia_id = :id"), {"id": aula.materia_id}
        )
        return str(fila.scalar_one())


def _pregunta_vf(banco_id: str) -> dict:
    return {
        "banco_id": banco_id,
        "texto": "¿El cielo es azul?",
        "respuesta_correcta": True,
        "unidad_tematica": "U1",
        "tema": "T1",
        "dificultad": "bajo",
        "importancia": "alto",
    }


async def test_no_se_carga_una_pregunta_verdadero_falso(aula_de_baja: Aula):
    banco_id = await _banco_de(aula_de_baja)

    respuesta = await pedir(
        "POST", "/preguntas/verdadero-falso", aula_de_baja.docente, json=_pregunta_vf(banco_id)
    )

    assert respuesta.status_code == 422, respuesta.text


async def test_no_se_carga_una_pregunta_de_opcion_multiple(aula_de_baja: Aula):
    banco_id = await _banco_de(aula_de_baja)
    cuerpo = _pregunta_vf(banco_id)
    del cuerpo["respuesta_correcta"]
    cuerpo["opciones"] = [
        {"texto": "A", "es_correcta": False},
        {"texto": "B", "es_correcta": True},
        {"texto": "C", "es_correcta": False},
        {"texto": "D", "es_correcta": False},
    ]

    respuesta = await pedir(
        "POST", "/preguntas/opcion-multiple", aula_de_baja.docente, json=cuerpo
    )

    assert respuesta.status_code == 422, respuesta.text


async def test_no_se_crea_una_actividad(aula_de_baja: Aula):
    ahora = datetime.now(UTC)

    respuesta = await pedir(
        "POST",
        "/actividades",
        aula_de_baja.docente,
        json={
            "materia_id": aula_de_baja.materia_id,
            "fecha_apertura": (ahora - timedelta(days=1)).isoformat(),
            "fecha_cierre": (ahora + timedelta(days=1)).isoformat(),
            "cantidad_preguntas": 1,
            "cantidad_intentos_permitidos": 1,
            "titulo": "Parcial",
            "comisiones_ids": [aula_de_baja.comision_id],
        },
    )

    assert respuesta.status_code == 422, respuesta.text


async def test_no_se_crea_una_sesion_en_vivo(aula_de_baja: Aula):
    respuesta = await pedir(
        "POST",
        "/sesiones-en-vivo",
        aula_de_baja.docente,
        json={
            "comision_id": aula_de_baja.comision_id,
            "cantidad_preguntas": 2,
            "tiempo_limite_por_pregunta_segundos": 30,
        },
    )

    assert respuesta.status_code == 422, respuesta.text


async def test_no_se_crea_una_comision(aula_de_baja: Aula):
    admin_id = str(uuid.uuid4())
    async with unidad_de_trabajo() as session:
        admin_id = str(
            (await session.execute(text("SELECT id FROM administrador LIMIT 1"))).scalar_one()
        )
    from src.shared.entities.tipo_perfil import TipoPerfil
    from tests.integration.inc6._helpers import headers_de

    respuesta = await pedir(
        "POST",
        "/comisiones",
        headers_de(uuid.UUID(admin_id), TipoPerfil.ADMINISTRADOR),
        json={
            "materia_id": aula_de_baja.materia_id,
            "horario": "ma 10-12",
            "administrador_id": admin_id,
        },
    )

    assert respuesta.status_code == 422, respuesta.text


async def test_la_comision_y_el_banco_se_siguen_consultando(aula_de_baja: Aula):
    comision = await pedir("GET", f"/comisiones/{aula_de_baja.comision_id}", aula_de_baja.docente)
    banco = await pedir(
        "GET", f"/bancos/{await _banco_de(aula_de_baja)}/preguntas", aula_de_baja.docente
    )

    assert comision.status_code == 200, comision.text
    assert banco.status_code == 200, banco.text
