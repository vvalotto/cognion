"""`US-RT-03` contra la API y la base: el cierre no queda a medias y la nota cuenta lo terminado.

Reproduce `ACT-DI-02` (cerrar dos veces) y `ANA-DI-01` (la nota contaba actividades abiertas) de la
revisión técnica de 2026-12, y el bloqueo del cierre de la comisión con actividades sin terminar.
"""

from __future__ import annotations

import pytest
from sqlalchemy import text

from src.shared.frameworks.db import unidad_de_trabajo
from tests.step_defs.actividad_evaluativa._eliminacion_api import eliminar_sesion
from tests.step_defs.actividad_evaluativa._constancia_api import (
    Aula,
    crear_actividad,
    finalizar,
    iniciar,
    limpiar,
    pedir,
    preparar_aula,
    responder,
)

pytestmark = pytest.mark.historia("US-RT-03")


@pytest.fixture(autouse=True)
async def base_limpia():
    await limpiar()
    yield
    await limpiar()


async def _cerrar(aula: Aula, actividad_id: str):
    return await pedir("POST", f"/actividades/{actividad_id}/cerrar", aula.docente)


async def _eventos_de(actividad_id: str) -> int:
    async with unidad_de_trabajo() as session:
        return (
            await session.execute(
                text("SELECT count(*) FROM events WHERE aggregate_id = CAST(:id AS uuid)"),
                {"id": actividad_id},
            )
        ).scalar_one()


async def _evaluacion_con(aula: Aula, actividad_id: str, valores: list[bool]) -> None:
    evaluacion = await iniciar(aula.estudiante, actividad_id)
    for indice, valor in enumerate(valores):
        await responder(aula.estudiante, evaluacion, indice, valor)
    await finalizar(aula.estudiante, evaluacion["id"])


async def _nota_de_evaluaciones(aula: Aula) -> float | None:
    respuesta = await pedir(
        "POST",
        f"/analytics/comisiones/{aula.comision_id}/resultado-final/vista-previa",
        aula.docente,
        json={"peso_evaluaciones": 1, "no_realizada_cuenta_cero": True},
    )
    assert respuesta.status_code == 200, respuesta.text
    filas = respuesta.json()["filas"]
    # El primer estudiante del aula es el que rindió; el otro no tiene nada.
    return max((f["evaluaciones"] for f in filas if f["evaluaciones"] is not None), default=None)


async def test_reproduccion_act_di_02_cerrar_dos_veces_responde_bien_y_no_agrega_eventos():
    aula = await preparar_aula()
    actividad_id = await crear_actividad(aula, 1)

    primera = await _cerrar(aula, actividad_id)
    eventos = await _eventos_de(actividad_id)
    segunda = await _cerrar(aula, actividad_id)

    assert primera.status_code == 200, primera.text
    assert segunda.status_code == 200, segunda.text
    assert await _eventos_de(actividad_id) == eventos


async def test_una_actividad_cerrada_no_recibe_mas_respuestas():
    aula = await preparar_aula()
    actividad_id = await crear_actividad(aula, 2)
    evaluacion = await iniciar(aula.estudiante, actividad_id)
    assert (await _cerrar(aula, actividad_id)).status_code == 200

    pregunta_id = evaluacion["preguntas_asignadas"][0]["pregunta_id"]
    respuesta = await pedir(
        "POST",
        f"/evaluaciones/{evaluacion['id']}/respuestas",
        aula.estudiante,
        json={"pregunta_id": pregunta_id, "contenido": {"valor": True}},
    )

    assert respuesta.status_code == 422, respuesta.text


async def test_reproduccion_ana_di_01_la_nota_cuenta_solo_las_actividades_terminadas():
    aula = await preparar_aula()
    terminada = await crear_actividad(aula, 1, "Terminada")
    await _evaluacion_con(aula, terminada, [True])
    assert (await _cerrar(aula, terminada)).status_code == 200
    abierta = await crear_actividad(aula, 1, "Abierta")
    await _evaluacion_con(aula, abierta, [False])

    assert await _nota_de_evaluaciones(aula) == 10.0

    assert (await _cerrar(aula, abierta)).status_code == 200
    assert await _nota_de_evaluaciones(aula) == 5.0


async def test_la_comision_no_cierra_con_una_actividad_abierta():
    aula = await preparar_aula()
    assert (await eliminar_sesion(aula.sesion_id, aula.docente)).status_code == 204
    actividad_id = await crear_actividad(aula, 1)

    bloqueada = await pedir("POST", f"/comisiones/{aula.comision_id}/cerrar", aula.docente)

    assert bloqueada.status_code == 422, bloqueada.text
    detalle = bloqueada.json()["detail"]
    assert detalle["codigo"] == "comision_con_trabajo_en_curso"
    assert detalle["actividades"] == 1

    assert (await _cerrar(aula, actividad_id)).status_code == 200
    cerrada = await pedir("POST", f"/comisiones/{aula.comision_id}/cerrar", aula.docente)
    assert cerrada.status_code == 200, cerrada.text
