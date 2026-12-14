"""Materia dada de baja y control único de docente asignado en Identidad (`US-RT-10`)."""

from __future__ import annotations

import uuid

import pytest

from src.identidad.entities.comision import Comision
from src.identidad.entities.errors import (
    ComisionNoAutorizada,
    ComisionNoExiste,
    MateriaDeshabilitada,
)
from src.identidad.entities.ports.materia_port import MateriaDTO
from src.identidad.use_cases.autorizacion_comision import obtener_comision_accesible
from src.identidad.use_cases.crear_comision import CrearComisionUseCase
from tests.unit.inc1._fakes import FakeComisionRepository, FakeMateriaPort

pytestmark = pytest.mark.historia("US-RT-10")


async def test_no_se_crea_una_comision_en_una_materia_dada_de_baja():
    repo, materias = FakeComisionRepository(), FakeMateriaPort()
    materia_id = uuid.uuid4()
    materias.materias[materia_id] = MateriaDTO(id=materia_id, nombre="IS", activa=False)

    with pytest.raises(MateriaDeshabilitada):
        await CrearComisionUseCase(repo, materias).execute(materia_id, "lu 10-12", uuid.uuid4())

    assert repo.comisiones == {}


async def _con_docente():
    repo = FakeComisionRepository()
    docente_id = uuid.uuid4()
    comision = Comision.crear(uuid.uuid4(), "lu 10-12", uuid.uuid4())
    comision.asignar_docente(docente_id)
    await repo.guardar(comision)
    return repo, comision, docente_id


async def test_el_docente_asignado_obtiene_la_comision():
    repo, comision, docente_id = await _con_docente()

    assert (await obtener_comision_accesible(repo, comision.id, docente_id)).id == comision.id


async def test_un_docente_no_asignado_no_obtiene_la_comision():
    repo, comision, _ = await _con_docente()

    with pytest.raises(ComisionNoAutorizada):
        await obtener_comision_accesible(repo, comision.id, uuid.uuid4())


async def test_el_administrador_no_se_filtra_por_su_rol():
    repo, comision, _ = await _con_docente()

    assert (await obtener_comision_accesible(repo, comision.id, None)).id == comision.id


async def test_una_comision_inexistente_se_informa_a_ambos():
    repo, _, docente_id = await _con_docente()

    for quien in (docente_id, None):
        with pytest.raises(ComisionNoExiste):
            await obtener_comision_accesible(repo, uuid.uuid4(), quien)
