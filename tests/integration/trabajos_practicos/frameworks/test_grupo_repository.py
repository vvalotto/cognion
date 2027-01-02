"""El repositorio de grupos: ida y vuelta, restricción única, historial y cuentas que figuran."""

from __future__ import annotations

import uuid

import pytest

from src.identidad.publico import ParticipantesDeComision
from src.shared.frameworks.db import unidad_de_trabajo
from src.trabajos_practicos.entities.errors import YaTieneGrupo
from src.trabajos_practicos.entities.grupo import Asignacion, Firma, Grupo, Hecho
from src.trabajos_practicos.entities.ports.grupo_repository_port import LugarDelGrupo
from src.trabajos_practicos.frameworks.repositories.grupo_repository import (
    SQLAlchemyGrupoRepository,
)
from src.trabajos_practicos.publico import UsoDeTrabajosPracticos
from tests.integration.trabajos_practicos._api import Catedra, ejecutar, limpiar, valor
from tests.unit.trabajos_practicos._fakes import AHORA

pytestmark = pytest.mark.historia("US-14.1.2")


@pytest.fixture
async def lugar():
    await limpiar()
    catedra = await Catedra.crear()
    comision = await catedra.comision()
    trabajo = await catedra.trabajo(comision, entregas=1)
    yield LugarDelGrupo(uuid.UUID(trabajo["id"]), uuid.UUID(comision))
    await limpiar()


def _grupo(lugar, numero=1, integrantes=()):
    return Grupo(uuid.uuid4(), lugar.trabajo_id, lugar.comision_id, numero, set(integrantes))


async def _guardar(*grupos):
    async with unidad_de_trabajo() as session:
        for grupo in grupos:
            await SQLAlchemyGrupoRepository(session).guardar(grupo)


async def _listar(lugar):
    async with unidad_de_trabajo() as session:
        return await SQLAlchemyGrupoRepository(session).listar(lugar)


async def _figura(cuenta):
    async with unidad_de_trabajo() as session:
        return await UsoDeTrabajosPracticos(session).cuenta_figura(cuenta)


async def test_ida_y_vuelta_y_lugar(lugar):
    entrega = await valor("SELECT id FROM trabajo_practico_entrega")
    uno, dos = _grupo(lugar, 1, [uuid.uuid4(), uuid.uuid4()]), _grupo(lugar, 2)
    uno.docentes = {uuid.uuid4()}
    uno.cambios_por_entrega = {entrega: {uuid.uuid4(), uuid.uuid4()}}

    await _guardar(dos, uno)

    assert await _listar(lugar) == [uno, dos]
    async with unidad_de_trabajo() as session:
        repositorio = SQLAlchemyGrupoRepository(session)
        assert await repositorio.lugar_de(uno.id) == lugar
        assert await repositorio.lugar_de(uuid.uuid4()) is None


async def test_la_base_no_admite_al_mismo_estudiante_en_dos_grupos(lugar):
    ana = uuid.uuid4()
    await _guardar(_grupo(lugar, 1, [ana]))

    async with unidad_de_trabajo() as session:
        with pytest.raises(YaTieneGrupo):
            await SQLAlchemyGrupoRepository(session).guardar(_grupo(lugar, 2, [ana]))

    assert await valor("SELECT count(*) FROM trabajo_practico_grupo") == 1


async def test_otro_error_de_la_base_no_se_disfraza(lugar):
    from sqlalchemy.exc import IntegrityError

    await _guardar(_grupo(lugar, 1))
    async with unidad_de_trabajo() as session:
        with pytest.raises(IntegrityError):
            await SQLAlchemyGrupoRepository(session).guardar(_grupo(lugar, 1))


async def test_el_historial_se_agrega_y_no_se_repite(lugar):
    ana, docente, autor = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    grupo, firma = _grupo(lugar), Firma(autor, AHORA)
    grupo.cambiar_integrantes(Hecho.GRUPO_ARMADO, [ana], firma)
    await _guardar(grupo)
    grupo.asignar(Asignacion.crear([docente], None), firma)
    await _guardar(grupo)
    await _guardar(grupo)

    filas = (
        await ejecutar(
            "SELECT hecho, anterior, nuevo, docente_id, en FROM trabajo_practico_historial"
            " ORDER BY id"
        )
    ).all()
    assert [tuple(f) for f in filas] == [
        ("grupo_armado", [], [str(ana)], autor, AHORA),
        ("docentes_cambiados", [], [str(docente)], autor, AHORA),
    ]


async def test_que_cuentas_figuran(lugar):
    entrega = await valor("SELECT id FROM trabajo_practico_entrega")
    definio = await valor("SELECT creado_por FROM trabajo_practico")
    autor, anulo, se_fue, integra, evalua, puntual = (uuid.uuid4() for _ in range(6))
    grupo, firma = _grupo(lugar), Firma(autor, AHORA)
    grupo.cambiar_integrantes(Hecho.GRUPO_ARMADO, [integra, se_fue], firma)
    grupo.cambiar_integrantes(Hecho.ESTUDIANTE_CAMBIADO, [integra], firma)
    grupo.asignar(Asignacion.crear([evalua], None), firma)
    grupo.asignar(Asignacion.crear([puntual], entrega), firma)
    await _guardar(grupo)
    await ejecutar(
        "INSERT INTO trabajo_practico_anulacion VALUES (:t, :c, :e, :d, now())",
        t=lugar.trabajo_id,
        c=lugar.comision_id,
        e=entrega,
        d=anulo,
    )

    for cuenta in (definio, anulo, autor, se_fue, integra, evalua, puntual):
        assert await _figura(cuenta)
    assert not await _figura(uuid.uuid4())


async def test_identidad_dice_quienes_participan_hoy(lugar):
    """Sin los dados de baja, los docentes deshabilitados ni los de otra comisión."""
    catedra, comision = Catedra(), str(lugar.comision_id)
    beto = await catedra.estudiante(comision, "Beto")
    ana = await catedra.estudiante(comision, "Ana")
    baja = await catedra.estudiante(comision, "Carla")
    await ejecutar("UPDATE inscripcion SET estado = 'de_baja' WHERE estudiante_id = :id", id=baja)
    zoe = await catedra.otro_docente(comision, "Zoe")
    fuera = await catedra.otro_docente(comision, "Aldo")
    await ejecutar("UPDATE usuario SET deshabilitada = true WHERE id = :id", id=fuera)

    async with unidad_de_trabajo() as session:
        participantes = ParticipantesDeComision(session)
        estudiantes = await participantes.estudiantes(lugar.comision_id)
        docentes = await participantes.docentes(lugar.comision_id)
        nadie = await participantes.docentes(uuid.uuid4())

    assert [str(p.id) for p in estudiantes] == [ana, beto]
    assert [str(p.id) for p in docentes][-1] == zoe
    assert {"Zoe", "docente"} == {p.nombre for p in docentes}
    assert nadie == []
