"""Consultas que Identidad publica sobre inscripciones, contra la base (`US-13.1.2`)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import pytest

from src.identidad.entities.comision import Comision
from src.identidad.entities.inscripcion import Inscripcion
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.repositories.comision_repository import SQLAlchemyComisionRepository
from src.identidad.frameworks.repositories.inscripcion_repository import (
    SQLAlchemyInscripcionRepository,
)
from src.identidad.frameworks.repositories.usuario_repository import SQLAlchemyUsuarioRepository
from src.identidad.publico import ComisionesDeIdentidad, CuentasDeIdentidad
from src.shared.entities.tipo_perfil import TipoPerfil

pytestmark = pytest.mark.historia("US-13.1.2")


async def _usuario(session, perfil: TipoPerfil) -> Usuario:
    usuario = Usuario.crear("U", f"u.{uuid.uuid4()}@x.com", "h", perfil)
    await SQLAlchemyUsuarioRepository(session).guardar(usuario)
    return usuario


async def _comision(session, materia, *, cerrada: bool = False, docente=None) -> uuid.UUID:
    admin = await _usuario(session, TipoPerfil.ADMINISTRADOR)
    repositorio = SQLAlchemyComisionRepository(session)
    comision = Comision.crear(materia, "lu 10-12", admin.id)
    await repositorio.guardar(comision)
    if docente is not None:
        comision.asignar_docente(docente)
    comision.cerrada = cerrada
    await repositorio.actualizar(comision)
    return comision.id


async def _estudiante(session) -> uuid.UUID:
    usuario = Usuario.crear_estudiante("Ana", f"e.{uuid.uuid4()}@x.com", "h")
    await SQLAlchemyUsuarioRepository(session).guardar(usuario)
    return usuario.id


async def test_publica_activas_y_de_baja_con_su_materia_y_si_estan_abiertas(session):
    materia = uuid.uuid4()
    cerrada = await _comision(session, materia, cerrada=True)
    dejada = await _comision(session, materia)
    abierta = await _comision(session, materia)
    estudiante = await _estudiante(session)
    repositorio = SQLAlchemyInscripcionRepository(session)
    inicio = datetime.now(UTC)
    await repositorio.guardar(Inscripcion(estudiante, cerrada, inicio))
    baja = Inscripcion(estudiante, dejada, inicio + timedelta(seconds=1))
    baja.dar_de_baja(por=estudiante, ahora=inicio + timedelta(seconds=2))
    await repositorio.guardar(baja)
    await repositorio.guardar(Inscripcion(estudiante, abierta, inicio + timedelta(seconds=3)))

    publicadas = await CuentasDeIdentidad(session).inscripciones_de(estudiante)

    assert [(i.comision_id, i.materia_id, i.activa, i.abierta) for i in publicadas] == [
        (cerrada, materia, True, False),
        (dejada, materia, False, True),
        (abierta, materia, True, True),
    ]
    assert await ComisionesDeIdentidad(session).estudiante_estuvo_en(estudiante, dejada)
    assert not await ComisionesDeIdentidad(session).estudiante_estuvo_en(estudiante, uuid.uuid4())


async def test_materias_activas_no_repite_ni_incluye_las_de_baja(session):
    isw, gp = uuid.uuid4(), uuid.uuid4()
    estudiante = await _estudiante(session)
    repositorio = SQLAlchemyInscripcionRepository(session)
    ahora = datetime.now(UTC)
    await repositorio.guardar(
        Inscripcion(estudiante, await _comision(session, isw, cerrada=True), ahora)
    )
    await repositorio.guardar(Inscripcion(estudiante, await _comision(session, isw), ahora))
    baja = Inscripcion(estudiante, await _comision(session, gp), ahora)
    baja.dar_de_baja(por=estudiante, ahora=ahora)
    await repositorio.guardar(baja)

    assert await repositorio.materias_activas(estudiante) == [isw]


async def test_comisiones_del_docente_son_las_suyas_de_esa_materia_incluidas_las_cerradas(session):
    isw, gp = uuid.uuid4(), uuid.uuid4()
    docente = (await _usuario(session, TipoPerfil.DOCENTE)).id
    abierta = await _comision(session, isw, docente=docente)
    cerrada = await _comision(session, isw, cerrada=True, docente=docente)
    await _comision(session, isw)
    await _comision(session, gp, docente=docente)

    comisiones = ComisionesDeIdentidad(session)

    assert await comisiones.comisiones_del_docente(docente, isw) == {abierta, cerrada}
    assert await comisiones.comisiones_del_docente(uuid.uuid4(), isw) == frozenset()
