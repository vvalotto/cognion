"""La regla de acceso del docente: una sola, sin modo «sin filtro» (`US-RT-08`, `ACT-PR-05`)."""

from __future__ import annotations

from uuid import uuid4

import pytest

from src.actividad_evaluativa.entities.errors import ComisionNoAutorizada, MateriaNoAutorizada
from src.actividad_evaluativa.use_cases.verificar_autorizacion_comision import (
    VerificarAutorizacionComisionService,
)
from tests.unit.inc3._fakes import FakeComisionConsultaPort

pytestmark = pytest.mark.historia("US-RT-08")


def _servicio():
    comisiones = FakeComisionConsultaPort()
    return VerificarAutorizacionComisionService(comisiones), comisiones


async def test_un_docente_asignado_pasa():
    servicio, comisiones = _servicio()
    docente_id, comision_id, materia_id = uuid4(), uuid4(), uuid4()
    comisiones.asignaciones.add((docente_id, comision_id))
    comisiones.materias[comision_id] = materia_id

    await servicio.verificar_comision(docente_id, comision_id)
    await servicio.verificar_materia(docente_id, materia_id)


async def test_un_docente_sin_asignacion_se_rechaza():
    servicio, _ = _servicio()

    with pytest.raises(ComisionNoAutorizada):
        await servicio.verificar_comision(uuid4(), uuid4())
    with pytest.raises(MateriaNoAutorizada):
        await servicio.verificar_materia(uuid4(), uuid4())


async def test_un_docente_sin_identificador_no_esquiva_la_comprobacion():
    servicio, _ = _servicio()

    with pytest.raises(ComisionNoAutorizada):
        await servicio.verificar_comision(None, uuid4())  # type: ignore[arg-type]
    with pytest.raises(MateriaNoAutorizada):
        await servicio.verificar_materia(None, uuid4())  # type: ignore[arg-type]
