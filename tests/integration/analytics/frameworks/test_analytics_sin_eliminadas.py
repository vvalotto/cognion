"""Analytics no cuenta lo eliminado (`US-MF-02`, `ADR-026`)."""

from __future__ import annotations

import uuid

import pytest

from src.analytics.frameworks.adapters.evaluacion_desempeno_consulta_port_in_process import (
    EvaluacionDesempenoConsultaPortInProcess,
)
from src.shared.frameworks.db import unidad_de_trabajo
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


async def test_actividades_abiertas_titulos_y_resumen_la_omiten():
    aula = await preparar_aula()
    eliminada = uuid.UUID(await crear_actividad(aula))
    vigente = uuid.UUID(await crear_actividad(aula, titulo="Parcial 2"))
    await eliminar_actividad(str(eliminada), aula.docente)

    async with unidad_de_trabajo() as session:
        consulta = EvaluacionDesempenoConsultaPortInProcess(session)
        abiertas = await consulta.listar_actividades_abiertas(
            uuid.UUID(aula.materia_id), uuid.UUID(aula.comision_id)
        )
        titulos = await consulta.obtener_titulos_actividades([eliminada, vigente])
        resumen = await consulta.obtener_actividad_resumen(eliminada)

    assert abiertas == [vigente]
    assert titulos == {vigente: "Parcial 2"}
    assert resumen is None


async def test_las_estadisticas_no_cuentan_una_evaluacion_de_una_eliminada():
    """Solo puede pasar con la coincidencia aceptada: se siembra la eliminación a mano."""
    from datetime import UTC, datetime

    from src.actividad_evaluativa.frameworks.event_store.sqlalchemy_event_store import (
        SQLAlchemyEventStore,
    )
    from tests._eventos import evento_completo

    aula = await preparar_aula()
    actividad_id = await crear_actividad(aula)
    estudiante_id = uuid.UUID(aula.estudiantes[0][0])
    iniciada = await pedir(
        "POST", "/evaluaciones", aula.estudiante, json={"actividad_id": actividad_id}
    )
    evaluacion_id = iniciada.json()["id"]
    await pedir("POST", f"/evaluaciones/{evaluacion_id}/finalizar", aula.estudiante)
    materia_id = uuid.UUID(aula.materia_id)

    async with unidad_de_trabajo() as session:
        consulta = EvaluacionDesempenoConsultaPortInProcess(session)
        assert await consulta.listar_evaluaciones_finalizadas([estudiante_id], materia_id)
        await SQLAlchemyEventStore(session).append(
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

    async with unidad_de_trabajo() as session:
        consulta = EvaluacionDesempenoConsultaPortInProcess(session)
        for filtro in (materia_id, None):
            assert await consulta.listar_evaluaciones_finalizadas([estudiante_id], filtro) == []
        assert await consulta.listar_respuestas_vigentes_de_materia(materia_id, None) == []


async def test_quien_esperaba_en_una_sala_eliminada_sigue_viendo_su_desempeno():
    aula = await preparar_aula()
    await unirse_a_sesion(aula.sesion_id, aula.estudiante)
    await eliminar_sesion(aula.sesion_id, aula.docente)

    respuesta = await pedir(
        "GET", f"/analytics/materias/{aula.materia_id}/mi-desempeno", aula.estudiante
    )

    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["sesiones_en_vivo"] == []
