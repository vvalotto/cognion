"""El repositorio de evaluaciones: ida y vuelta, bloqueos y cuentas que figuran."""

from __future__ import annotations

import asyncio
import uuid

import pytest

from src.shared.frameworks.db import unidad_de_trabajo
from src.trabajos_practicos.entities.evaluacion_de_entrega import (
    Cierre,
    Valor,
)
from src.trabajos_practicos.entities.historial_de_evaluacion import (
    HechoDeEvaluacion,
)
from src.trabajos_practicos.entities.grupo import Firma
from src.trabajos_practicos.frameworks.repositories.evaluacion_repository import (
    SQLAlchemyEvaluacionRepository,
)
from src.trabajos_practicos.frameworks.repositories.trabajo_practico_repository import (
    SQLAlchemyTrabajoPracticoRepository,
)
from src.trabajos_practicos.publico import UsoDeTrabajosPracticos
from tests.integration.trabajos_practicos._api import Aula, limpiar
from tests.unit.trabajos_practicos._fakes import AHORA

pytestmark = pytest.mark.historia("US-14.2.1")


@pytest.fixture
async def aula():
    await limpiar()
    yield await Aula.crear()
    await limpiar()


def _clave(aula):
    return uuid.UUID(aula.grupo), uuid.UUID(aula.entrega)


async def _marcar(aula, docente, valor=Valor.ALCANZADO, *, antes_de_guardar=None):
    """Marca el primer criterio en su propia transacción."""
    criterio = uuid.UUID(aula.criterios["Cohesión"])
    async with unidad_de_trabajo() as session:
        repositorio = SQLAlchemyEvaluacionRepository(session)
        evaluacion = await repositorio.obtener_para_modificar(*_clave(aula))
        evaluacion.marcar(criterio, valor, Firma(docente, AHORA))
        if antes_de_guardar is not None:
            await antes_de_guardar()
        await repositorio.guardar(evaluacion)
    return evaluacion


async def _leer(aula):
    async with unidad_de_trabajo() as session:
        return await SQLAlchemyEvaluacionRepository(session).obtener(*_clave(aula))


async def test_ida_y_vuelta_y_listado(aula):
    docente = uuid.uuid4()
    assert (await _leer(aula)).por_docente == {}

    guardada = await _marcar(aula, docente)

    assert await _leer(aula) == guardada
    grupo, entrega = _clave(aula)
    async with unidad_de_trabajo() as session:
        repositorio = SQLAlchemyEvaluacionRepository(session)
        todos = [grupo, uuid.UUID(aula.ajeno)]
        assert await repositorio.listar(todos, entrega) == {grupo: guardada}
        assert await repositorio.listar([], entrega) == {}


async def test_el_segundo_espera_al_primero_y_no_lo_pisa(aula):
    uno, dos = uuid.uuid4(), uuid.uuid4()
    empezo, orden = asyncio.Event(), []

    async def demorar():
        empezo.set()
        await asyncio.sleep(0.3)
        orden.append("primero")

    async def segundo():
        await empezo.wait()
        await _marcar(aula, dos, Valor.SUPERADO)
        orden.append("segundo")

    await asyncio.gather(_marcar(aula, uno, antes_de_guardar=demorar), segundo())

    assert orden == ["primero", "segundo"]
    assert (await _leer(aula)).por_docente.keys() == {uno, dos}


async def test_evaluar_no_hace_esperar_a_otro_que_evalua_pero_si_a_quien_edita(aula):
    trabajo = uuid.UUID(aula.trabajo["id"])

    async def tomar(compartido):
        async with unidad_de_trabajo() as session:
            await SQLAlchemyTrabajoPracticoRepository(session).obtener_para_modificar(
                trabajo, compartido=compartido
            )

    async with unidad_de_trabajo() as session:
        await SQLAlchemyTrabajoPracticoRepository(session).obtener_para_modificar(
            trabajo, compartido=True
        )
        await asyncio.wait_for(tomar(True), timeout=2)
        with pytest.raises(TimeoutError):
            await asyncio.wait_for(tomar(False), timeout=0.3)


async def test_quien_evaluo_figura_en_un_trabajo_practico(aula):
    docente = uuid.uuid4()
    await _marcar(aula, docente)

    async with unidad_de_trabajo() as session:
        assert await UsoDeTrabajosPracticos(session).cuenta_figura(docente)
        assert not await UsoDeTrabajosPracticos(session).cuenta_figura(uuid.uuid4())


@pytest.mark.historia("US-14.2.2")
async def test_el_cierre_va_y_vuelve_con_su_historial(aula):
    uno, dos, reabre, estudiante = (uuid.uuid4() for _ in range(4))
    await _marcar(aula, uno)
    await _marcar(aula, dos)
    cierre = Cierre(AHORA, frozenset({estudiante}), frozenset({uno}))

    async with unidad_de_trabajo() as session:
        repositorio = SQLAlchemyEvaluacionRepository(session)
        evaluacion = await repositorio.obtener_para_modificar(*_clave(aula))
        evaluacion.cerrar(cierre, Firma(uno, AHORA))
        await repositorio.guardar(evaluacion)
    assert (await _leer(aula)) == evaluacion
    assert evaluacion.cierre == cierre

    async with unidad_de_trabajo() as session:
        repositorio = SQLAlchemyEvaluacionRepository(session)
        evaluacion = await repositorio.obtener_para_modificar(*_clave(aula))
        evaluacion.reabrir(Firma(reabre, AHORA))
        await repositorio.guardar(evaluacion)
        historial = await repositorio.historial(*_clave(aula))
        assert [(r.hecho, r.firma.docente_id) for r in historial] == [
            (HechoDeEvaluacion.ENTREGA_CERRADA, uno),
            (HechoDeEvaluacion.ENTREGA_REABIERTA, reabre),
        ]
        uso = UsoDeTrabajosPracticos(session)
        assert await uso.cuenta_figura(estudiante) and await uso.cuenta_figura(reabre)
    assert (await _leer(aula)).cierre == cierre
