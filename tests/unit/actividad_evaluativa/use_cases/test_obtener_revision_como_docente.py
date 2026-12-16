"""`ObtenerRevisionComoDocenteUseCase`: el docente ve solo a los estudiantes de sus comisiones."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest

from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
)
from src.actividad_evaluativa.entities.eventos_registro import para_almacenar
from src.actividad_evaluativa.entities.errors import EvaluacionNoAutorizada, EvaluacionNoExiste
from src.actividad_evaluativa.entities.evaluacion import Evaluacion
from src.actividad_evaluativa.entities.ports.event_store_port import EventoParaAlmacenar
from src.actividad_evaluativa.use_cases.obtener_revision_como_docente import (
    ObtenerRevisionComoDocenteUseCase,
)
from src.actividad_evaluativa.use_cases.obtener_revision_evaluacion import (
    AGGREGATE_TYPE_EVALUACION,
    ObtenerRevisionEvaluacionUseCase,
)
from tests.unit.inc3._fakes import (
    FakeComisionConsultaPort,
    FakeEstudianteConsultaPort,
    FakeEventStore,
    FakePreguntaConsultaPort,
)

pytestmark = pytest.mark.historia("US-RT-08")


async def _evaluacion_finalizada(event_store: FakeEventStore):
    """Una evaluación sin preguntas, ya finalizada; devuelve su id y el del estudiante."""
    actividad_id, estudiante_id = uuid4(), uuid4()
    evaluacion_id = Evaluacion.id_para(actividad_id, estudiante_id)
    eventos = [
        EventoParaAlmacenar(
            event_type="EvaluacionIniciada",
            payload={
                "evaluacion_id": str(evaluacion_id),
                "actividad_id": str(actividad_id),
                "estudiante_id": str(estudiante_id),
                "preguntas_asignadas": [],
                "ocurrido_en": "2026-01-01T00:00:00+00:00",
            },
        ),
        EventoParaAlmacenar(
            event_type="EvaluacionFinalizada",
            payload={
                "evaluacion_id": str(evaluacion_id),
                "actor": "estudiante",
                "ocurrido_en": "2026-01-01T02:00:00+00:00",
            },
        ),
    ]
    await event_store.append(AGGREGATE_TYPE_EVALUACION, evaluacion_id, 0, eventos)
    return evaluacion_id, estudiante_id


async def _sembrar_actividad(event_store: FakeEventStore, actividad_id: UUID, comision_id: UUID):
    """La actividad de la evaluación, dirigida a `comision_id`."""
    ahora = datetime.now(UTC)
    _, evento = ActividadEvaluativaPeriodoAbierto.crear(
        materia_id=uuid4(),
        titulo="Parcial",
        fecha_apertura=ahora,
        fecha_cierre=ahora + timedelta(days=1),
        cantidad_preguntas=1,
        cantidad_intentos_permitidos=1,
        ahora=ahora,
        comisiones_ids=frozenset({comision_id}),
    )
    payload = para_almacenar(evento)
    payload.payload["actividad_id"] = str(actividad_id)
    await event_store.append("ActividadEvaluativaPeriodoAbierto", actividad_id, 0, [payload])


async def _armar(*, con_comision: bool = True):
    event_store = FakeEventStore()
    evaluacion_id, estudiante_id = await _evaluacion_finalizada(event_store)
    comision_id, docente_id = uuid4(), uuid4()
    estudiantes = FakeEstudianteConsultaPort()
    if con_comision:
        estudiantes.comisiones_por_estudiante[estudiante_id] = comision_id
    else:
        estudiantes.estudiantes_sin_comision.add(estudiante_id)
    iniciada = (await event_store.load(AGGREGATE_TYPE_EVALUACION, evaluacion_id))[0]
    await _sembrar_actividad(event_store, UUID(iniciada.payload["actividad_id"]), comision_id)
    comisiones = FakeComisionConsultaPort()
    comisiones.asignaciones.add((docente_id, comision_id))
    revision = ObtenerRevisionEvaluacionUseCase(FakePreguntaConsultaPort(), event_store)
    use_case = ObtenerRevisionComoDocenteUseCase(revision, event_store, estudiantes, comisiones)
    return use_case, evaluacion_id, docente_id


async def test_el_docente_de_la_comision_del_estudiante_ve_la_revision():
    use_case, evaluacion_id, docente_id = await _armar()

    revision = await use_case.execute(evaluacion_id, docente_id)

    assert revision.evaluacion_id == evaluacion_id


async def test_un_docente_sin_asignacion_a_esa_comision_no_la_ve():
    use_case, evaluacion_id, _ = await _armar()

    with pytest.raises(EvaluacionNoAutorizada):
        await use_case.execute(evaluacion_id, uuid4())


async def test_un_estudiante_sin_comision_no_se_revisa():
    use_case, evaluacion_id, docente_id = await _armar(con_comision=False)

    with pytest.raises(EvaluacionNoAutorizada):
        await use_case.execute(evaluacion_id, docente_id)


async def test_una_evaluacion_inexistente_no_existe():
    use_case, _, docente_id = await _armar()

    with pytest.raises(EvaluacionNoExiste):
        await use_case.execute(uuid4(), docente_id)
