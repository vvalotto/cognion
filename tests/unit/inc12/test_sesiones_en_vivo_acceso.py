"""`US-12.3.2`: acceso al stream de una sesión en vivo, compartido por sus casos de uso."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

import pytest

from src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo import ActividadEvaluativaEnVivo
from src.actividad_evaluativa.entities.errors import ConcurrenciaOptimistaError, SesionNoExiste
from src.actividad_evaluativa.entities.evaluacion import Evaluacion
from src.actividad_evaluativa.use_cases.sesiones_en_vivo import SesionesEnVivo
from tests.unit.inc3._fakes import FakeEventStore

AHORA = datetime(2026, 11, 29, 12, 0, tzinfo=UTC)


def _sesion():
    preguntas = Evaluacion.armar_preguntas_asignadas([uuid.uuid4()])
    return ActividadEvaluativaEnVivo.crear(uuid.uuid4(), uuid.uuid4(), preguntas, 30, ahora=AHORA)


async def test_guarda_y_vuelve_a_cargar_con_la_longitud_del_stream() -> None:
    sesiones = SesionesEnVivo(FakeEventStore())
    sesion, creada = _sesion()

    await sesiones.guardar(sesion.id, 0, creada)

    assert await sesiones.cargar(sesion.id) == (sesion, 1)


async def test_una_sesion_sin_stream_no_existe() -> None:
    with pytest.raises(SesionNoExiste):
        await SesionesEnVivo(FakeEventStore()).cargar(uuid.uuid4())


async def test_una_version_atrasada_se_rechaza() -> None:
    sesiones = SesionesEnVivo(FakeEventStore())
    sesion, creada = _sesion()
    await sesiones.guardar(sesion.id, 0, creada)

    with pytest.raises(ConcurrenciaOptimistaError):
        await sesiones.guardar(sesion.id, 0, creada)
