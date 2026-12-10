"""Resultado final de una comisión cerrada contra Postgres (`US-MF-04b`, `ADR-038`).

La historia se siembra como eventos del dominio (los mismos que escribe la aplicación) y todo lo
demás pasa por la API: cierre, reapertura, resultado y reporte PDF.

Requiere una base descartable (`DATABASE_URL` inline). El escenario de rendimiento de `ADR-038` se
mide a pedido, con `MEDIR_RENDIMIENTO=1` y `--no-cov`: en el CI la cobertura y la máquina compartida
lo volverían una falla intermitente.
"""

from __future__ import annotations

import asyncio
import io
import os
import time
import uuid
from collections.abc import AsyncIterator
from typing import Any

import pytest
from httpx import Response
from pypdf import PdfReader
from sqlalchemy import text

from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import SessionLocal
from tests.integration.analytics._resultado_final import (
    actividad_cerrada,
    cantidad_de_fotos,
    cerrar_comision,
    comision_con_docente,
    evaluacion_finalizada,
    pedir,
    ruta_resultado,
    sembrar,
    sesion_finalizada,
    vaciar,
)
from tests.integration.inc6._helpers import crear_estudiantes, headers_de

pytestmark = pytest.mark.historia("US-MF-04b")


@pytest.fixture(autouse=True)
async def base_sin_historia() -> AsyncIterator[None]:
    """Sin eventos ni fotos antes y después de cada test."""
    await vaciar()
    yield
    await vaciar()


async def _historia() -> tuple[uuid.UUID, dict[str, str], list[str], uuid.UUID]:
    """Tres estudiantes, dos actividades y una sesión en vivo.

    Evaluaciones: 7,5 / 2,5 / 0. En vivo: 5 / 10 / 0. Final: 6,3 / 6,3 / 0.
    """
    comision_id, materia_id, docente = await comision_con_docente()
    ids = [estudiante for estudiante, _ in await crear_estudiantes(str(comision_id), 3)]
    primera, filas = actividad_cerrada(materia_id, "Parcial 1", comision_id)
    segunda, mas = actividad_cerrada(materia_id, "Parcial 2", comision_id)
    filas += mas
    filas += evaluacion_finalizada(primera, ids[0], 4) + evaluacion_finalizada(segunda, ids[0], 2)
    filas += evaluacion_finalizada(primera, ids[1], 2)
    en_vivo, ranking = sesion_finalizada(comision_id, materia_id, {ids[0]: 450, ids[1]: 900})
    await sembrar(filas + en_vivo, ranking)
    return comision_id, docente, ids, segunda


def _finales(respuesta: Response) -> list[tuple[str, float | None, float | None, float | None]]:
    return [
        (f["nombre"], f["evaluaciones"], f["en_vivo"], f["final"])
        for f in respuesta.json()["filas"]
    ]


async def test_calcula_guarda_y_repite_la_misma_foto():
    comision_id, docente, _, _ = await _historia()
    await cerrar_comision(comision_id, docente)

    primera = await pedir("GET", ruta_resultado(comision_id), docente)
    segunda = await pedir("GET", ruta_resultado(comision_id), docente)

    assert primera.status_code == 200, primera.text
    assert _finales(primera) == [
        ("Estudiante 0", 7.5, 5.0, 6.3),
        ("Estudiante 1", 2.5, 10.0, 6.3),
        ("Estudiante 2", 0.0, 0.0, 0.0),
    ]
    cuerpo = primera.json()
    assert cuerpo["politica_id"] == "ponderada-v1"
    assert [a["titulo"] for a in cuerpo["actividades"]] == ["Parcial 1", "Parcial 2"]
    assert len(cuerpo["sesiones"]) == 1
    assert segunda.json() == cuerpo
    assert await cantidad_de_fotos() == 1


async def test_el_reporte_pdf_trae_las_notas():
    comision_id, docente, _, _ = await _historia()
    await cerrar_comision(comision_id, docente)

    respuesta = await pedir("GET", ruta_resultado(comision_id, "/reporte.pdf"), docente)

    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.headers["content-type"] == "application/pdf"
    assert "attachment" in respuesta.headers["content-disposition"]
    texto = "\n".join(p.extract_text() for p in PdfReader(io.BytesIO(respuesta.content)).pages)
    for esperado in ("Estudiante 0", "Estudiante 2", "6,3", "Parcial 1", "ponderada-v1"):
        assert esperado in texto
    assert await cantidad_de_fotos() == 1


async def test_reabrir_y_volver_a_cerrar_da_otra_foto_y_conserva_la_anterior():
    comision_id, docente, ids, segunda_actividad = await _historia()
    await cerrar_comision(comision_id, docente)
    antes = await pedir("GET", ruta_resultado(comision_id), docente)

    reabierta = await pedir("POST", f"/comisiones/{comision_id}/reabrir", docente)
    assert reabierta.status_code == 200, reabierta.text
    mientras = await pedir("GET", ruta_resultado(comision_id), docente)
    await sembrar(evaluacion_finalizada(segunda_actividad, ids[1], 4), [])
    await cerrar_comision(comision_id, docente)
    despues = await pedir("GET", ruta_resultado(comision_id), docente)

    assert mientras.status_code == 409
    assert _finales(antes)[1] == ("Estudiante 1", 2.5, 10.0, 6.3)
    assert _finales(despues)[1] == ("Estudiante 1", 7.5, 10.0, 8.8)
    assert await cantidad_de_fotos() == 2


async def test_dos_pedidos_a_la_vez_dejan_una_sola_foto():
    comision_id, docente, _, _ = await _historia()
    await cerrar_comision(comision_id, docente)

    respuestas = await asyncio.gather(
        *(pedir("GET", ruta_resultado(comision_id), docente) for _ in range(4))
    )

    assert [r.status_code for r in respuestas] == [200] * 4
    assert len({r.json()["calculado_en"] for r in respuestas}) == 1
    assert await cantidad_de_fotos() == 1


async def test_comision_abierta_y_docente_ajeno_no_obtienen_resultado():
    comision_id, docente, _, _ = await _historia()
    ajeno = headers_de(uuid.uuid4(), TipoPerfil.DOCENTE)

    abierta = await pedir("GET", ruta_resultado(comision_id), docente)
    await cerrar_comision(comision_id, docente)
    de_otro = await pedir("GET", ruta_resultado(comision_id), ajeno)
    pdf_de_otro = await pedir("GET", ruta_resultado(comision_id, "/reporte.pdf"), ajeno)

    assert abierta.status_code == 409
    assert (de_otro.status_code, pdf_de_otro.status_code) == (403, 403)
    assert await cantidad_de_fotos() == 0


@pytest.mark.skipif(
    not os.getenv("MEDIR_RENDIMIENTO"),
    reason="medición de tiempo: se corre a pedido (MEDIR_RENDIMIENTO=1), sin cobertura",
)
async def test_con_10800_evaluaciones_la_foto_y_el_reporte_entran_en_el_escenario():
    """`ADR-038`: comisión de 60 con 10.800 evaluaciones guardadas; < 2 s la primera, < 1 s después."""
    comision_id, materia_id, docente = await comision_con_docente()
    propios = [e for e, _ in await crear_estudiantes(str(comision_id), 60)]
    ajenos = [str(uuid.uuid4()) for _ in range(300)]
    filas: list[dict[str, Any]] = []
    for numero in range(30):
        actividad_id, creada = actividad_cerrada(materia_id, f"Actividad {numero:02d}", comision_id)
        filas += creada
        for estudiante in propios + ajenos:
            filas += evaluacion_finalizada(actividad_id, estudiante, numero % 5)
    en_vivo, ranking = sesion_finalizada(
        comision_id, materia_id, {e: n * 10 for n, e in enumerate(propios)}
    )
    await sembrar(filas + en_vivo, ranking)
    async with SessionLocal() as sesion:
        await sesion.execute(text("ANALYZE events"))
        await sesion.commit()
    await cerrar_comision(comision_id, docente)

    inicio = time.perf_counter()
    primera = await pedir("GET", ruta_resultado(comision_id, "/reporte.pdf"), docente)
    en_frio = time.perf_counter() - inicio
    inicio = time.perf_counter()
    segunda = await pedir("GET", ruta_resultado(comision_id, "/reporte.pdf"), docente)
    desde_la_foto = time.perf_counter() - inicio

    print(f"primera: {en_frio:.2f} s · desde la foto: {desde_la_foto:.2f} s")
    assert (primera.status_code, segunda.status_code) == (200, 200)
    assert en_frio < 2.0
    assert desde_la_foto < 1.0
