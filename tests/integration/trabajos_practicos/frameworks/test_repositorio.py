"""El repositorio de trabajos prácticos: concurrencia, orden y limpieza de filas."""

from __future__ import annotations

import asyncio
import uuid

import pytest

from src.shared.frameworks.db import unidad_de_trabajo
from src.trabajos_practicos.entities.errors import ComisionConTrabajo
from src.trabajos_practicos.entities.trabajo_practico import ContenidoDeEntrega, TrabajoPractico
from src.trabajos_practicos.frameworks.repositories.trabajo_practico_repository import (
    SQLAlchemyTrabajoPracticoRepository,
)
from src.trabajos_practicos.publico import UsoDeTrabajosPracticos
from tests.integration.trabajos_practicos._api import Catedra, limpiar, valor
from tests.unit.trabajos_practicos._fakes import AHORA

pytestmark = pytest.mark.historia("US-14.1.1")


@pytest.fixture(autouse=True)
async def base_vacia():
    await limpiar()
    yield
    await limpiar()


def _trabajo(*comisiones, materia=None):
    trabajo = TrabajoPractico.definir(materia or uuid.uuid4(), "TP", uuid.uuid4(), AHORA)
    trabajo.agregar_entrega(ContenidoDeEntrega.crear("Propuesta", "", ["A", "B"]))
    for comision in comisiones:
        trabajo.aplicar_a(comision)
    return trabajo


async def _guardar(trabajo):
    async with unidad_de_trabajo() as session:
        await SQLAlchemyTrabajoPracticoRepository(session).guardar(trabajo)


async def _leer(trabajo_id):
    async with unidad_de_trabajo() as session:
        return await SQLAlchemyTrabajoPracticoRepository(session).obtener(trabajo_id)


async def test_ida_y_vuelta_del_agregado_entero():
    comision = uuid.uuid4()
    trabajo = _trabajo(comision)
    trabajo.anular_entrega(trabajo.entregas[0].id, comision, uuid.uuid4(), AHORA)

    await _guardar(trabajo)

    assert await _leer(trabajo.id) == trabajo


async def test_reemplazar_la_rubrica_no_deja_criterios_huerfanos():
    trabajo = _trabajo()
    await _guardar(trabajo)
    trabajo.cambiar_entrega(
        trabajo.entregas[0].id, ContenidoDeEntrega.crear("Propuesta", "", ["C", "D", "E"])
    )

    await _guardar(trabajo)

    assert (await _leer(trabajo.id)).entregas[0].textos() == ("C", "D", "E")
    assert await valor("SELECT count(*) FROM trabajo_practico_criterio") == 3


async def test_la_restriccion_de_la_comision_se_traduce_y_no_deja_nada_a_medias():
    comision = uuid.uuid4()
    await _guardar(_trabajo(comision))

    async with unidad_de_trabajo() as session:
        with pytest.raises(ComisionConTrabajo):
            await SQLAlchemyTrabajoPracticoRepository(session).guardar(_trabajo(comision))

    assert await valor("SELECT count(*) FROM trabajo_practico") == 1
    assert await valor("SELECT count(*) FROM trabajo_practico_entrega") == 1


async def test_dos_entregas_agregadas_a_la_vez_quedan_las_dos():
    """El segundo pedido espera al primero (`SELECT … FOR UPDATE`): no pisa su entrega."""
    catedra = await Catedra.crear()
    trabajo = await catedra.trabajo(await catedra.comision(), entregas=0)

    respuestas = await asyncio.gather(
        *(
            catedra.pedir("POST", f"/{trabajo['id']}/entregas", nombre=n, criterios=["A"])
            for n in ("Una", "Otra", "Tercera")
        )
    )

    assert [r.status_code for r in respuestas] == [201] * 3
    visto = await catedra.ver(trabajo["id"])
    assert {e["nombre"] for e in visto["entregas"]} == {"Una", "Otra", "Tercera"}


async def test_la_interfaz_publica_dice_que_esta_en_uso():
    comision, materia = uuid.uuid4(), uuid.uuid4()
    await _guardar(_trabajo(comision, materia=materia))

    async with unidad_de_trabajo() as session:
        uso = UsoDeTrabajosPracticos(session)
        assert await uso.comision_tiene_trabajo(comision)
        assert await uso.materia_tiene_trabajos(materia)
        assert not await uso.comision_tiene_trabajo(uuid.uuid4())
        assert not await uso.materia_tiene_trabajos(uuid.uuid4())
