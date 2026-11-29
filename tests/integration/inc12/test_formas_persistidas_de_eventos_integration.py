"""Caracterización de las 18 formas persistidas de los eventos (`US-12.3.2`, `ADR-002`).

Recorre los circuitos por la API, lee la tabla `events` y compara la **forma** de cada payload (claves, tipos y
valores deterministas) con `golden/formas_de_eventos.json`, generada con el código anterior al cambio. Los
identificadores, instantes, enunciados y valores que dependen del reloj se reemplazan por su tipo.

Requiere una base descartable (`DATABASE_URL` inline): vacía `events`.
"""

from __future__ import annotations

import json
import re
import uuid
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from httpx import ASGITransport, AsyncClient
from sqlalchemy import text

from src.app import app
from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.inc6._helpers import (
    crear_estudiante,
    headers_docente_de_comision,
    preparar_sesion,
)

GOLDEN = Path(__file__).parent / "golden" / "formas_de_eventos.json"
_SEGUN_EL_RELOJ = {"puntaje", "tiempo_respuesta_segundos"}
_INSTANTE = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(\.\d+)?\+00:00$")


def _forma(valor: Any, clave: str = "") -> Any:
    if clave in _SEGUN_EL_RELOJ:
        return f"<{type(valor).__name__}>"
    if isinstance(valor, dict):
        return {k: _forma(v, k) for k, v in sorted(valor.items())}
    if isinstance(valor, list):
        return [_forma(v, clave) for v in valor]
    if isinstance(valor, str):
        if _INSTANTE.match(valor):
            return "<instante>"
        if valor.startswith("Pregunta "):
            return "<enunciado>"
        try:
            uuid.UUID(valor)
        except ValueError:
            return valor
        return "<uuid>"
    return valor


async def _post(client: AsyncClient, ruta: str, headers: dict, cuerpo: dict | None = None) -> Any:
    respuesta = await client.post(ruta, json=cuerpo, headers=headers)
    assert respuesta.status_code < 300, f"{ruta}: {respuesta.status_code} {respuesta.text}"
    return respuesta.json()


async def _periodo_abierto(client: AsyncClient, materia_id: str, comision_id: str) -> None:
    docente = await headers_docente_de_comision(comision_id)
    _, estudiante = await crear_estudiante(comision_id)
    apertura = datetime.now(UTC) - timedelta(days=1)
    actividad = await _post(
        client,
        "/actividades",
        docente,
        {
            "materia_id": materia_id,
            "fecha_apertura": apertura.isoformat(),
            "fecha_cierre": (apertura + timedelta(days=7)).isoformat(),
            "cantidad_preguntas": 1,
            "cantidad_intentos_permitidos": 2,
            "titulo": "Parcial",
            "comisiones_ids": [comision_id],
        },
    )
    ruta = f"/actividades/{actividad['id']}"
    nueva = (apertura + timedelta(days=9)).isoformat()
    for sufijo, cuerpo in (
        ("periodo", {"nueva_fecha_cierre": nueva}),
        ("titulo", {"nuevo_titulo": "Otro"}),
    ):
        respuesta = await client.patch(f"{ruta}/{sufijo}", json=cuerpo, headers=docente)
        assert respuesta.status_code == 200, respuesta.text
    evaluacion = await _post(client, "/evaluaciones", estudiante, {"actividad_id": actividad["id"]})
    base = f"/evaluaciones/{evaluacion['id']}"
    pregunta = evaluacion["preguntas_asignadas"][0]["pregunta_id"]
    await _post(
        client,
        f"{base}/respuestas",
        estudiante,
        {"pregunta_id": pregunta, "contenido": {"opcion_indice": 1}},
    )
    for accion in ("suspender", "reanudar", "finalizar"):
        await _post(client, f"{base}/{accion}", estudiante)
    await _post(client, f"{ruta}/cerrar", docente)


async def _en_vivo(client: AsyncClient, sesion_id: str, comision_id: str) -> None:
    docente = await headers_docente_de_comision(comision_id)
    _, estudiante = await crear_estudiante(comision_id)
    base = f"/sesiones-en-vivo/{sesion_id}"
    await _post(client, f"{base}/unirse", estudiante)
    await _post(client, f"{base}/iniciar", docente)
    await _post(client, f"{base}/mostrar-opciones", docente)
    estado = (await client.get(base, headers=estudiante)).json()
    pregunta = estado["pregunta_actual"]["pregunta_id"]
    opciones = estado["pregunta_actual"]["opciones"]
    contenido = {"opcion_indice": 1} if opciones else {"valor": True}
    await _post(
        client, f"{base}/responder", estudiante, {"pregunta_id": pregunta, "contenido": contenido}
    )
    for accion in ("cerrar-pregunta", "avanzar", "finalizar"):
        await _post(client, f"{base}/{accion}", docente)


async def _materia_de(sesion_id: str) -> str:
    async with unidad_de_trabajo() as session:
        resultado = await session.execute(
            text(
                "SELECT payload->>'materia_id' FROM events "
                "WHERE aggregate_id = :id AND event_type = 'SesionEnVivoCreada'"
            ),
            {"id": uuid.UUID(sesion_id)},
        )
        return str(resultado.scalar_one())


async def _formas_actuales() -> dict[str, list[str]]:
    async with unidad_de_trabajo() as session:
        filas = await session.execute(text("SELECT event_type, payload FROM events"))
        formas: dict[str, set[str]] = {}
        for tipo, payload in filas:
            formas.setdefault(tipo, set()).add(
                json.dumps(_forma(payload), sort_keys=True, ensure_ascii=False)
            )
    return {tipo: sorted(valores) for tipo, valores in sorted(formas.items())}


async def test_las_formas_persistidas_de_los_18_eventos_no_cambian() -> None:
    async with unidad_de_trabajo() as session:
        await session.execute(text("DELETE FROM events"))
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        for opcion_multiple in (True, False):
            sesion_id, comision_id = await preparar_sesion(2, opcion_multiple=opcion_multiple)
            await _en_vivo(client, sesion_id, comision_id)
            if opcion_multiple:
                docente = await headers_docente_de_comision(comision_id)
                await _periodo_abierto(client, await _materia_de(sesion_id), comision_id)
                otra = await _post(
                    client,
                    "/sesiones-en-vivo",
                    docente,
                    {
                        "comision_id": comision_id,
                        "cantidad_preguntas": 1,
                        "tiempo_limite_por_pregunta_segundos": 30,
                        "unidad_tematica": "Unidad 1",
                        "tema": "Tema",
                    },
                )
                await _post(client, f"/sesiones-en-vivo/{otra['id']}/cancelar", docente)

    actuales = await _formas_actuales()

    assert len(actuales) == 18, sorted(actuales)
    if not GOLDEN.exists():
        GOLDEN.write_text(
            json.dumps(actuales, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    assert actuales == json.loads(GOLDEN.read_text(encoding="utf-8"))
