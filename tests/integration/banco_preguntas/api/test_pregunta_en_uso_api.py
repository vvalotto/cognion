"""`US-RT-01` contra la API y la base: versiones de preguntas, baja en uso y ediciones simultáneas."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import text

from src.shared.frameworks.db import unidad_de_trabajo
from tests.step_defs.actividad_evaluativa._eliminacion_api import (
    crear_actividad,
    eliminar_sesion,
    limpiar,
    pedir,
    preparar_aula,
)

pytestmark = pytest.mark.historia("US-RT-01")


@pytest.fixture(autouse=True)
async def base_limpia():
    await limpiar()
    yield
    await limpiar()


async def _preguntas(aula) -> list[dict]:
    """Las preguntas activas de la materia, en el orden del listado."""
    async with unidad_de_trabajo() as session:
        banco_id = (
            await session.execute(
                text("SELECT id FROM banco WHERE materia_id = :m"), {"m": aula.materia_id}
            )
        ).scalar_one()
    listado = await pedir("GET", f"/bancos/{banco_id}/preguntas", aula.docente)
    assert listado.status_code == 200, listado.text
    return listado.json()["preguntas"]


def _edicion(pregunta: dict, **cambios) -> dict:
    base = {
        "texto": pregunta["texto"],
        "unidad_tematica": pregunta["unidad_tematica"],
        "tema": pregunta["tema"],
        "dificultad": pregunta["dificultad"],
        "importancia": pregunta["importancia"],
        "respuesta_correcta": pregunta.get("respuesta_correcta"),
    }
    return {**base, **cambios}


async def test_editar_crea_una_version_nueva_en_el_mismo_lugar_del_listado():
    aula = await preparar_aula()
    antes = await _preguntas(aula)

    respuesta = await pedir(
        "PUT",
        f"/preguntas/{antes[1]['id']}",
        aula.docente,
        json=_edicion(antes[1], texto="Texto corregido"),
    )

    assert respuesta.status_code == 200, respuesta.text
    nueva = respuesta.json()
    assert nueva["id"] != antes[1]["id"] and nueva["texto"] == "Texto corregido"
    despues = await _preguntas(aula)
    assert [p["id"] for p in despues] == [antes[0]["id"], nueva["id"], antes[2]["id"]]
    async with unidad_de_trabajo() as session:
        fila = (
            await session.execute(
                text("SELECT activa, texto FROM pregunta_plantilla WHERE id = :id"),
                {"id": antes[1]["id"]},
            )
        ).one()
    assert fila.activa is False and fila.texto == antes[1]["texto"]


async def test_editar_sin_cambios_devuelve_la_misma():
    aula = await preparar_aula()
    pregunta = (await _preguntas(aula))[0]

    respuesta = await pedir(
        "PUT", f"/preguntas/{pregunta['id']}", aula.docente, json=_edicion(pregunta)
    )

    assert respuesta.status_code == 200 and respuesta.json()["id"] == pregunta["id"]
    assert len(await _preguntas(aula)) == 3


async def test_dos_ediciones_simultaneas_dejan_una_sola_version_activa():
    aula = await preparar_aula()
    pregunta = (await _preguntas(aula))[0]

    respuestas = await asyncio.gather(
        *[
            pedir(
                "PUT",
                f"/preguntas/{pregunta['id']}",
                aula.docente,
                json=_edicion(pregunta, texto=f"Versión {i}"),
            )
            for i in range(2)
        ]
    )

    assert sorted(r.status_code for r in respuestas) == [200, 409]
    assert len(await _preguntas(aula)) == 3


async def test_baja_bloqueada_por_una_sesion_en_vivo_sin_terminar_y_permitida_al_eliminarla():
    aula = await preparar_aula()
    pregunta = (await _preguntas(aula))[0]

    bloqueada = await pedir("DELETE", f"/preguntas/{pregunta['id']}", aula.docente)

    assert bloqueada.status_code == 409, bloqueada.text
    assert bloqueada.json()["detail"]["codigo"] == "pregunta_en_uso"
    assert "sesión en vivo" in bloqueada.json()["detail"]["mensaje"]
    assert (await eliminar_sesion(aula.sesion_id, aula.docente)).status_code == 204
    assert (await pedir("DELETE", f"/preguntas/{pregunta['id']}", aula.docente)).status_code == 204


async def test_baja_bloqueada_por_una_actividad_que_quedaria_sin_preguntas():
    aula = await preparar_aula()
    await eliminar_sesion(aula.sesion_id, aula.docente)
    await crear_actividad(aula, titulo="Parcial 1")  # sortea 1 pregunta de 3
    preguntas = await _preguntas(aula)

    for pregunta in preguntas[:2]:
        assert (
            await pedir("DELETE", f"/preguntas/{pregunta['id']}", aula.docente)
        ).status_code == 204
    ultima = await pedir("DELETE", f"/preguntas/{preguntas[2]['id']}", aula.docente)

    assert ultima.status_code == 409, ultima.text
    assert "Parcial 1" in ultima.json()["detail"]["mensaje"]


async def test_cambiar_el_tema_de_la_ultima_pregunta_que_necesita_una_actividad_se_rechaza():
    aula = await preparar_aula()
    await eliminar_sesion(aula.sesion_id, aula.docente)
    ahora = datetime.now(UTC)
    creada = await pedir(
        "POST",
        "/actividades",
        aula.docente,
        json={
            "materia_id": aula.materia_id,
            "fecha_apertura": (ahora - timedelta(days=1)).isoformat(),
            "fecha_cierre": (ahora + timedelta(days=1)).isoformat(),
            "cantidad_preguntas": 1,
            "cantidad_intentos_permitidos": 1,
            "titulo": "Parcial 1",
            "comisiones_ids": [aula.comision_id],
            "unidad_tematica": "Unidad 1",
            "tema": "Tema",
        },
    )
    assert creada.status_code == 201, creada.text
    preguntas = await _preguntas(aula)
    for pregunta in preguntas[:2]:
        await pedir("DELETE", f"/preguntas/{pregunta['id']}", aula.docente)

    respuesta = await pedir(
        "PUT",
        f"/preguntas/{preguntas[2]['id']}",
        aula.docente,
        json=_edicion(preguntas[2], tema="Otro tema"),
    )

    assert respuesta.status_code == 409, respuesta.text
    assert respuesta.json()["detail"]["codigo"] == "pregunta_en_uso"


async def test_iniciar_una_evaluacion_sin_preguntas_suficientes_responde_409_y_no_500():
    aula = await preparar_aula()
    await eliminar_sesion(aula.sesion_id, aula.docente)
    actividad_id = await crear_actividad(aula)
    async with unidad_de_trabajo() as session:  # baja por fuera de la regla, como un dato viejo
        await session.execute(text("UPDATE pregunta_plantilla SET activa = false"))

    respuesta = await pedir(
        "POST", "/evaluaciones", aula.estudiante, json={"actividad_id": actividad_id}
    )

    assert respuesta.status_code == 409, respuesta.text
