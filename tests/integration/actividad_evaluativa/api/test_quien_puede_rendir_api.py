"""`US-RT-02` contra la API y la base: la comisión es obligatoria y solo rinden los de sus comisiones.

Incluye la reproducción de `ACT-DI-01` de la revisión técnica de 2026-12 y la migración de datos que
asigna comisiones a las actividades anteriores.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import text

from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
)
from src.actividad_evaluativa.entities.eventos import ActividadEvaluativaCreada
from src.actividad_evaluativa.entities.eventos_registro import historia, para_almacenar
from src.actividad_evaluativa.frameworks.event_store.sqlalchemy_event_store import (
    SQLAlchemyEventStore,
)
from src.actividad_evaluativa.frameworks.migraciones.asignar_comisiones import (
    asignar_comisiones,
    quitar_comisiones_asignadas,
)
from src.identidad.entities.comision import Comision
from src.identidad.frameworks.repositories.comision_repository import (
    SQLAlchemyComisionRepository,
)
from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.inc6._helpers import crear_estudiante
from tests.step_defs.actividad_evaluativa._constancia_api import (
    Aula,
    crear_actividad,
    limpiar,
    pedir,
    preparar_aula,
)

pytestmark = pytest.mark.historia("US-RT-02")

_AGREGADO = "ActividadEvaluativaPeriodoAbierto"


@pytest.fixture(autouse=True)
async def base_limpia():
    await limpiar()
    yield
    await limpiar()


def _cuerpo(aula: Aula, **extra) -> dict:
    ahora = datetime.now(UTC)
    return {
        "materia_id": aula.materia_id,
        "fecha_apertura": (ahora - timedelta(days=1)).isoformat(),
        "fecha_cierre": (ahora + timedelta(days=1)).isoformat(),
        "cantidad_preguntas": 1,
        "cantidad_intentos_permitidos": 1,
        "titulo": "Parcial",
        **extra,
    }


async def _otra_comision_de(aula: Aula) -> str:
    """Una segunda comisión de la misma materia, con un estudiante propio."""
    async with unidad_de_trabajo() as session:
        admin_id = (
            await session.execute(text("SELECT id FROM administrador LIMIT 1"))
        ).scalar_one()
        comision = Comision.crear(uuid.UUID(aula.materia_id), "ma 18-20", admin_id)
        await SQLAlchemyComisionRepository(session).guardar(comision)
    return str(comision.id)


async def _iniciar(headers: dict[str, str], actividad_id: str):
    return await pedir("POST", "/evaluaciones", headers, json={"actividad_id": actividad_id})


async def _evaluaciones_guardadas() -> int:
    async with unidad_de_trabajo() as session:
        return (
            await session.execute(
                text("SELECT count(*) FROM events WHERE aggregate_type = 'Evaluacion'")
            )
        ).scalar_one()


async def test_crear_sin_comisiones_se_rechaza_y_no_guarda_nada():
    aula = await preparar_aula()

    respuesta = await pedir(
        "POST", "/actividades", aula.docente, json=_cuerpo(aula, comisiones_ids=[])
    )

    assert respuesta.status_code == 422, respuesta.text
    async with unidad_de_trabajo() as session:
        creadas = (
            await session.execute(
                text(f"SELECT count(*) FROM events WHERE aggregate_type = '{_AGREGADO}'")
            )
        ).scalar_one()
    assert creadas == 0


async def test_crear_con_una_comision_ajena_se_rechaza():
    aula = await preparar_aula()
    ajena = await preparar_aula()

    respuesta = await pedir(
        "POST", "/actividades", aula.docente, json=_cuerpo(aula, comisiones_ids=[ajena.comision_id])
    )

    assert respuesta.status_code == 403, respuesta.text


async def test_reproduccion_act_di_01_un_estudiante_de_otra_materia_no_inicia():
    aula = await preparar_aula()
    otra_materia = await preparar_aula()
    actividad_id = await crear_actividad(aula, 1)

    respuesta = await _iniciar(otra_materia.estudiante, actividad_id)

    assert respuesta.status_code == 403, respuesta.text
    assert "comisión" in respuesta.json()["detail"]
    assert await _evaluaciones_guardadas() == 0


async def test_un_estudiante_de_otra_comision_de_la_misma_materia_no_inicia():
    aula = await preparar_aula()
    otra = await _otra_comision_de(aula)
    _, headers_de_la_otra = await crear_estudiante(otra)
    actividad_id = await crear_actividad(aula, 1)

    respuesta = await _iniciar(headers_de_la_otra, actividad_id)

    assert respuesta.status_code == 403, respuesta.text
    assert await _evaluaciones_guardadas() == 0


async def test_quien_no_corresponde_recibe_403_aunque_la_actividad_este_cerrada():
    aula = await preparar_aula()
    otra_materia = await preparar_aula()
    actividad_id = await crear_actividad(aula, 1)
    cerrada = await pedir("POST", f"/actividades/{actividad_id}/cerrar", aula.docente)
    assert cerrada.status_code == 200, cerrada.text

    assert (await _iniciar(otra_materia.estudiante, actividad_id)).status_code == 403
    assert (await _iniciar(aula.estudiante, actividad_id)).status_code == 422


async def test_el_listado_del_estudiante_solo_trae_las_de_su_comision():
    aula = await preparar_aula()
    otra = await _otra_comision_de(aula)
    _, headers_de_la_otra = await crear_estudiante(otra)
    await crear_actividad(aula, 1)

    propia = await pedir(
        "GET", f"/actividades/mis-actividades?materia_id={aula.materia_id}", aula.estudiante
    )
    ajena = await pedir(
        "GET", f"/actividades/mis-actividades?materia_id={aula.materia_id}", headers_de_la_otra
    )

    assert propia.status_code == 200 and len(propia.json()) == 1, propia.text
    assert ajena.status_code == 200 and ajena.json() == [], ajena.text


async def _crear_actividad_anterior(materia_id: uuid.UUID) -> uuid.UUID:
    """Una actividad como las creadas antes de `US-RT-02`: sin comisiones en su evento inicial."""
    ahora = datetime.now(UTC)
    creada = ActividadEvaluativaCreada(
        actividad_id=uuid.uuid4(),
        materia_id=materia_id,
        fecha_apertura=ahora - timedelta(days=1),
        fecha_cierre=ahora + timedelta(days=1),
        cantidad_preguntas=1,
        cantidad_intentos_permitidos=1,
        titulo="Anterior",
        comisiones_ids=frozenset(),
        ocurrido_en=ahora,
    )
    async with unidad_de_trabajo() as session:
        await SQLAlchemyEventStore(session).append(
            _AGREGADO, creada.actividad_id, 0, [para_almacenar(creada)]
        )
    return creada.actividad_id


async def _comisiones_de(actividad_id: uuid.UUID) -> frozenset[uuid.UUID]:
    async with unidad_de_trabajo() as session:
        eventos = await SQLAlchemyEventStore(session).load(_AGREGADO, actividad_id)
    return ActividadEvaluativaPeriodoAbierto.reconstruir(historia(eventos)).comisiones_ids


async def _migrar() -> list[str]:
    async with unidad_de_trabajo() as session:
        conexion = await session.connection()
        return await conexion.run_sync(asignar_comisiones)


async def test_la_migracion_asigna_las_comisiones_de_la_materia_y_se_puede_repetir():
    aula = await preparar_aula()
    otra = await _otra_comision_de(aula)
    actividad_id = await _crear_actividad_anterior(uuid.UUID(aula.materia_id))

    assert await _migrar() == []
    asignadas = await _comisiones_de(actividad_id)
    assert asignadas == {uuid.UUID(aula.comision_id), uuid.UUID(otra)}

    assert await _migrar() == []
    async with unidad_de_trabajo() as session:
        eventos = await SQLAlchemyEventStore(session).load(_AGREGADO, actividad_id)
    assert [e.event_type for e in eventos] == ["ActividadEvaluativaCreada", "ComisionesAsignadas"]

    _, headers_otra = await crear_estudiante(otra)
    assert (await _iniciar(aula.estudiante, str(actividad_id))).status_code in (200, 409)
    assert (await _iniciar(headers_otra, str(actividad_id))).status_code in (200, 409)


async def test_la_migracion_informa_la_actividad_de_una_materia_sin_comisiones():
    actividad_id = await _crear_actividad_anterior(uuid.uuid4())

    assert await _migrar() == [str(actividad_id)]
    assert await _comisiones_de(actividad_id) == frozenset()


async def test_la_bajada_de_la_migracion_borra_los_eventos_que_agrego():
    aula = await preparar_aula()
    actividad_id = await _crear_actividad_anterior(uuid.UUID(aula.materia_id))
    await _migrar()

    async with unidad_de_trabajo() as session:
        await (await session.connection()).run_sync(quitar_comisiones_asignadas)

    assert await _comisiones_de(actividad_id) == frozenset()
