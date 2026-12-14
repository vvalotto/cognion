"""Una materia dada de baja no admite actividades ni sesiones en vivo (`US-RT-10`)."""

from __future__ import annotations

from uuid import uuid4

import pytest

from src.actividad_evaluativa.entities.errors import MateriaDeshabilitada, MateriaNoExiste
from src.actividad_evaluativa.entities.ports.materia_consulta_port import MateriaDTO
from src.actividad_evaluativa.use_cases._materia_activa import exigir_materia_activa
from src.actividad_evaluativa.use_cases.crear_sesion_en_vivo import CrearSesionEnVivoUseCase
from src.actividad_evaluativa.use_cases.sesiones_en_vivo import SesionesEnVivo
from tests._reloj import RelojDePrueba
from tests.unit.inc3._fakes import (
    DOCENTE_DE_PRUEBA,
    FakeComisionConsultaPort,
    FakeEventStore,
    FakeMateriaConsultaPort,
    FakePreguntaConsultaPort,
)

pytestmark = pytest.mark.historia("US-RT-10")


def _materias(*, activa: bool) -> tuple[FakeMateriaConsultaPort, object]:
    materias, materia_id = FakeMateriaConsultaPort(), uuid4()
    materias.materias[materia_id] = MateriaDTO(id=materia_id, nombre="IS", activa=activa)
    return materias, materia_id


async def test_una_materia_activa_se_devuelve():
    materias, materia_id = _materias(activa=True)

    assert (await exigir_materia_activa(materias, materia_id)).id == materia_id


async def test_una_materia_dada_de_baja_se_rechaza():
    materias, materia_id = _materias(activa=False)

    with pytest.raises(MateriaDeshabilitada):
        await exigir_materia_activa(materias, materia_id)


async def test_una_materia_inexistente_se_rechaza():
    with pytest.raises(MateriaNoExiste):
        await exigir_materia_activa(FakeMateriaConsultaPort(), uuid4())


async def test_no_se_crea_una_sesion_en_vivo_en_una_materia_dada_de_baja():
    materias, materia_id = _materias(activa=False)
    comision_id = uuid4()
    comisiones = FakeComisionConsultaPort()
    comisiones.materias[comision_id] = materia_id
    preguntas = FakePreguntaConsultaPort()
    preguntas.ids_activas[materia_id] = [uuid4() for _ in range(10)]
    event_store = FakeEventStore()
    caso = CrearSesionEnVivoUseCase(
        comisiones, preguntas, materias, SesionesEnVivo(event_store), RelojDePrueba()
    )

    with pytest.raises(MateriaDeshabilitada):
        await caso.execute(comision_id, 5, 30, docente_id=DOCENTE_DE_PRUEBA)

    assert event_store._streams == {}
