"""Un test por lector de la postcondición «una actividad eliminada no existe» (`US-MF-02`).

Las listas, el detalle y las operaciones por la API se cubren en los escenarios BDD; acá van los
lectores que recorren streams y los endpoints de una sesión que los escenarios no tocan.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

import pytest
from fastapi import WebSocketDisconnect
from fastapi.testclient import TestClient

from src.actividad_evaluativa.frameworks.dependencies import (
    build_verificar_vencimientos_use_case,
)
from src.actividad_evaluativa.frameworks.event_store.sqlalchemy_event_store import (
    SQLAlchemyEventStore,
)
from src.actividad_evaluativa.frameworks.repositories.actividad_query_repository import (
    SQLAlchemyActividadQueryRepository,
)
from src.app import app
from src.shared.frameworks.db import unidad_de_trabajo
from tests._eventos import evento_completo
from tests._reloj import RelojDePrueba
from tests.integration.inc6._helpers import correr, unirse_a_sesion
from tests.step_defs.actividad_evaluativa._eliminacion_api import (
    crear_actividad,
    eliminar_actividad,
    eliminar_sesion,
    limpiar,
    pedir,
    preparar_aula,
)

pytestmark = pytest.mark.historia("US-MF-02")


@pytest.fixture(autouse=True)
def base_limpia():
    correr(limpiar())
    yield
    correr(limpiar())


async def _aula_con_actividad_eliminada():
    aula = await preparar_aula()
    actividad_id = await crear_actividad(aula)
    assert (await eliminar_actividad(actividad_id, aula.docente)).status_code == 204
    return aula, uuid.UUID(actividad_id)


async def test_la_consulta_de_actividades_la_omite():
    aula, actividad_id = await _aula_con_actividad_eliminada()
    vigente = await crear_actividad(aula, titulo="Parcial 2")

    async with unidad_de_trabajo() as session:
        consulta = SQLAlchemyActividadQueryRepository(session)
        assert await consulta.obtener(actividad_id) is None
        listadas = await consulta.listar_por_materia(uuid.UUID(aula.materia_id))

    assert [str(resumen.id) for resumen in listadas] == [vigente]


async def test_eliminar_no_modifica_los_eventos_guardados():
    aula = await preparar_aula()
    actividad_id = uuid.UUID(await crear_actividad(aula))

    async with unidad_de_trabajo() as session:
        antes = await SQLAlchemyEventStore(session).load(
            "ActividadEvaluativaPeriodoAbierto", actividad_id
        )
    await eliminar_actividad(str(actividad_id), aula.docente)
    async with unidad_de_trabajo() as session:
        despues = await SQLAlchemyEventStore(session).load(
            "ActividadEvaluativaPeriodoAbierto", actividad_id
        )

    assert despues[:-1] == antes
    assert despues[-1].event_type == "ActividadEvaluativaEliminada"


async def test_una_evaluacion_suelta_no_se_puede_responder_ni_corta_el_verificador():
    """La coincidencia aceptada: se inició en el mismo instante en que se eliminaba."""
    aula = await preparar_aula()
    actividad_id = await crear_actividad(aula)
    iniciada = await pedir(
        "POST", "/evaluaciones", aula.estudiante, json={"actividad_id": actividad_id}
    )
    evaluacion = iniciada.json()
    async with unidad_de_trabajo() as session:
        store = SQLAlchemyEventStore(session)
        await store.append(
            "ActividadEvaluativaPeriodoAbierto",
            uuid.UUID(actividad_id),
            1,
            [
                evento_completo(
                    event_type="ActividadEvaluativaEliminada",
                    payload={
                        "actividad_id": actividad_id,
                        "ocurrido_en": datetime.now(UTC).isoformat(),
                    },
                )
            ],
        )

    respuesta = await pedir(
        "POST",
        f"/evaluaciones/{evaluacion['id']}/respuestas",
        aula.estudiante,
        json={
            "pregunta_id": evaluacion["preguntas_asignadas"][0]["pregunta_id"],
            "contenido": {"valor": True},
        },
    )
    assert respuesta.status_code == 404, respuesta.text

    async with unidad_de_trabajo() as session:
        use_case = build_verificar_vencimientos_use_case(session)
        resumen = await use_case.execute()

    assert resumen.finalizadas == 0


@pytest.mark.parametrize("ruta", ["participantes", "ranking"])
async def test_las_consultas_de_una_sesion_eliminada_responden_que_no_existe(ruta):
    aula = await preparar_aula()
    await eliminar_sesion(aula.sesion_id, aula.docente)

    respuesta = await pedir("GET", f"/sesiones-en-vivo/{aula.sesion_id}/{ruta}", aula.docente)

    assert respuesta.status_code == 404, respuesta.text


@pytest.mark.parametrize("comando", ["mostrar-opciones", "cerrar-pregunta", "avanzar", "finalizar"])
async def test_los_comandos_de_una_sesion_eliminada_responden_que_no_existe(comando):
    aula = await preparar_aula()
    await eliminar_sesion(aula.sesion_id, aula.docente)

    respuesta = await pedir("POST", f"/sesiones-en-vivo/{aula.sesion_id}/{comando}", aula.docente)

    assert respuesta.status_code == 404, respuesta.text


def test_no_se_puede_conectar_al_canal_de_una_sesion_eliminada():
    aula = correr(preparar_aula())
    correr(unirse_a_sesion(aula.sesion_id, aula.estudiante))
    correr(eliminar_sesion(aula.sesion_id, aula.docente))
    token = aula.estudiante["Authorization"].split()[1]

    with TestClient(app) as client, pytest.raises(WebSocketDisconnect):
        with client.websocket_connect(
            f"/sesiones-en-vivo/{aula.sesion_id}/canal?token={token}"
        ) as canal:
            canal.receive_json()


async def test_el_verificador_sigue_finalizando_las_demas():
    """Con una actividad eliminada en el medio, las vencidas se siguen finalizando."""
    aula, _ = await _aula_con_actividad_eliminada()
    vigente = await crear_actividad(aula, titulo="Parcial 2")
    await pedir("POST", "/evaluaciones", aula.estudiante, json={"actividad_id": vigente})

    async with unidad_de_trabajo() as session:
        use_case = build_verificar_vencimientos_use_case(session)
        use_case._reloj = RelojDePrueba(datetime.now(UTC) + timedelta(days=3))
        resumen = await use_case.execute()

    assert resumen.finalizadas == 1
