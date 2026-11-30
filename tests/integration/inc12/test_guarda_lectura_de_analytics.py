"""Guarda de `ADR-032` (`AC-03`): cada reporte lee solo lo que consulta, y una vez.

Se siembra la historia de la comisión consultada y la de otra materia, se ejecuta cada reporte y se
miran las consultas que hace sobre `events`. Los reportes que hoy no cumplen están en las listas
`PENDIENTE_*` como `xfail` estricto: al corregirlos, el test falla hasta que se borren de la lista
(`US-12.4.4`).

Requiere una base descartable (`DATABASE_URL` inline).
"""

from __future__ import annotations

import importlib.util
import uuid
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

import pytest
from sqlalchemy import event, text

from src.shared.frameworks.db import SessionLocal

RAIZ = Path(__file__).resolve().parents[3]
_spec = importlib.util.spec_from_file_location(
    "medir_reportes_analytics", RAIZ / "scripts" / "medir_reportes_analytics.py"
)
assert _spec is not None and _spec.loader is not None
escenario = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(escenario)

REPORTES = (
    "desempeno_por_comision",
    "evolucion_de_la_comision",
    "evolucion_de_un_estudiante",
    "desempeno_de_un_estudiante",
    "preguntas_falladas",
    "error_por_tema",
    "completitud_de_una_actividad",
)
# Pendiente de `US-12.4.4`: leen una vez por cada estudiante de la comisión.
PENDIENTE_UNA_LECTURA = {"desempeno_por_comision", "evolucion_de_la_comision"}
# Pendiente de `US-12.4.4`: traen todos los eventos de un tipo y filtran en Python.
PENDIENTE_FILTRO = set(REPORTES)


def _casos(pendientes: set[str]) -> list[Any]:
    # `raises`: solo se acepta que falle la comprobación; un error de otro tipo se ve.
    marca = pytest.mark.xfail(
        strict=True, raises=AssertionError, reason="pendiente de US-12.4.4 (ADR-032)"
    )
    return [pytest.param(r, id=r, marks=[marca] if r in pendientes else []) for r in REPORTES]


async def _vaciar() -> None:
    async with SessionLocal() as sesion:
        await sesion.execute(text("DELETE FROM events"))
        await sesion.commit()


@pytest.fixture(autouse=True)
async def sin_eventos() -> AsyncIterator[None]:
    """La tabla `events` vacía antes y después."""
    await _vaciar()
    yield
    await _vaciar()


async def _consultas_sobre_eventos(nombre: str, alumnos: int) -> list[str]:
    """Siembra, ejecuta el reporte y devuelve el SQL que lee `events`."""
    materia = uuid.uuid4()
    estudiantes = [uuid.uuid4() for _ in range(alumnos)]
    actividades = [uuid.uuid4(), uuid.uuid4()]
    filas = list(escenario.historial(materia, estudiantes, actividades))
    filas += list(escenario.historial(uuid.uuid4(), [uuid.uuid4()], [uuid.uuid4()]))
    consultas: list[str] = []

    def anotar(_conexion: Any, _cursor: Any, sql: str, *_resto: Any) -> None:
        if sql.lstrip().startswith("SELECT") and "FROM events" in sql:
            consultas.append(" ".join(sql.split()))

    async with SessionLocal() as sesion:
        await sesion.execute(escenario.insert(escenario.EventoModel), filas)
        await sesion.commit()
        comision = escenario.Comision(estudiantes, uuid.uuid4())
        reporte = escenario.reportes(sesion, comision, materia, actividades[0])[nombre]
        motor = sesion.bind.sync_engine
        event.listen(motor, "before_cursor_execute", anotar)
        try:
            await reporte()
        finally:
            event.remove(motor, "before_cursor_execute", anotar)
    assert consultas, f"{nombre} no leyó eventos: la prueba no está probando nada"
    return consultas


def _filtra(sql: str) -> bool:
    """El `WHERE` acota por agregado o por una clave del evento, no solo por su tipo."""
    condicion = sql.partition(" WHERE ")[2].partition(" ORDER BY ")[0]
    return "events.aggregate_id" in condicion or "events.payload" in condicion


@pytest.mark.parametrize("nombre", _casos(PENDIENTE_UNA_LECTURA))
async def test_las_lecturas_no_dependen_de_cuantos_estudiantes_hay(nombre: str) -> None:
    """Con 2 o con 6 estudiantes, el reporte hace la misma cantidad de consultas."""
    pocos = len(await _consultas_sobre_eventos(nombre, 2))
    await _vaciar()
    muchos = len(await _consultas_sobre_eventos(nombre, 6))

    assert pocos == muchos


@pytest.mark.parametrize("nombre", _casos(PENDIENTE_FILTRO))
async def test_ninguna_consulta_trae_todos_los_eventos(nombre: str) -> None:
    """Toda lectura de `events` se acota en la base."""
    sin_filtro = [sql for sql in await _consultas_sobre_eventos(nombre, 2) if not _filtra(sql)]

    assert not sin_filtro
