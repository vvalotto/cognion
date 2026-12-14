from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import pytest

from src.actividad_evaluativa.entities.errors import ActividadNoExiste, ConcurrenciaOptimistaError
from src.actividad_evaluativa.entities.evaluacion import EstadoEvaluacion, Evaluacion
from src.actividad_evaluativa.entities.ports.evaluacion_activa_query_port import (
    EvaluacionActivaResumen,
)
from src.actividad_evaluativa.entities.ports.event_store_port import EventoParaAlmacenar
from src.actividad_evaluativa.entities.ports.materia_consulta_port import MateriaDTO
from src.actividad_evaluativa.use_cases.cerrar_actividad import (
    AGGREGATE_TYPE,
    CerrarActividadUseCase,
)
from src.actividad_evaluativa.use_cases.finalizar_evaluacion import (
    AGGREGATE_TYPE_EVALUACION,
    FinalizarEvaluacionUseCase,
)
from src.actividad_evaluativa.use_cases.verificar_autorizacion_comision import (
    VerificarAutorizacionComisionService,
)
from tests._reloj import RelojDePrueba
from tests.unit.inc3._fakes import (
    DOCENTE_DE_PRUEBA,
    FakeComisionConsultaPort,
    FakeEventStore,
    FakeMateriaConsultaPort,
    FakeNotificacionPort,
)
from tests.unit.inc3.test_modificar_periodo_disponibilidad_use_case import (
    FakeEvaluacionActivaQueryPort,
    _resumen_activo,
)


def _use_case(
    event_store: FakeEventStore,
    evaluacion_activa_query,
    materia_consulta: FakeMateriaConsultaPort | None = None,
    notificacion: FakeNotificacionPort | None = None,
) -> CerrarActividadUseCase:
    return CerrarActividadUseCase(
        event_store,
        evaluacion_activa_query,
        FinalizarEvaluacionUseCase(event_store, RelojDePrueba()),
        materia_consulta or FakeMateriaConsultaPort(),
        notificacion or FakeNotificacionPort(),
        VerificarAutorizacionComisionService(FakeComisionConsultaPort()),
        RelojDePrueba(),
    )


def _fechas() -> tuple[datetime, datetime]:
    apertura = datetime.now(UTC)
    cierre = apertura + timedelta(days=7)
    return apertura, cierre


async def _crear_actividad(
    event_store: FakeEventStore,
    fecha_apertura: datetime,
    fecha_cierre: datetime,
    materia_id: UUID | None = None,
    titulo: str = "",
    comisiones_ids: list[UUID] | None = None,
) -> UUID:
    actividad_id = uuid4()
    await event_store.append(
        AGGREGATE_TYPE,
        actividad_id,
        0,
        [
            EventoParaAlmacenar(
                event_type="ActividadEvaluativaCreada",
                payload={
                    "actividad_id": str(actividad_id),
                    "materia_id": str(materia_id or uuid4()),
                    "fecha_apertura": fecha_apertura.isoformat(),
                    "fecha_cierre": fecha_cierre.isoformat(),
                    "cantidad_preguntas": 5,
                    "cantidad_intentos_permitidos": 1,
                    "titulo": titulo,
                    "comisiones_ids": [str(c) for c in (comisiones_ids or [])],
                    "ocurrido_en": fecha_apertura.isoformat(),
                },
            )
        ],
    )
    return actividad_id


async def _iniciar_evaluacion(event_store: FakeEventStore, actividad_id: UUID) -> UUID:
    estudiante_id, pregunta_id = uuid4(), uuid4()
    evaluacion_id = Evaluacion.id_para(actividad_id, estudiante_id)
    await event_store.append(
        AGGREGATE_TYPE_EVALUACION,
        evaluacion_id,
        0,
        [
            EventoParaAlmacenar(
                event_type="EvaluacionIniciada",
                payload={
                    "evaluacion_id": str(evaluacion_id),
                    "actividad_id": str(actividad_id),
                    "estudiante_id": str(estudiante_id),
                    "preguntas_asignadas": [{"pregunta_id": str(pregunta_id), "orden": 0}],
                    "ocurrido_en": "2026-01-01T00:00:00+00:00",
                },
            )
        ],
    )
    return evaluacion_id


class _EventStoreQueChoca(FakeEventStore):
    """Falla una vez al finalizar la evaluación `choca_en`, como si el estudiante hubiera escrito antes."""

    def __init__(self) -> None:
        super().__init__()
        self.choca_en: UUID | None = None

    async def append(self, aggregate_type, aggregate_id, expected_sequence_number, events):  # type: ignore[no-untyped-def]
        if aggregate_id == self.choca_en and events[0].event_type == "EvaluacionFinalizada":
            raise ConcurrenciaOptimistaError(
                aggregate_type, aggregate_id, expected_sequence_number, expected_sequence_number + 1
            )
        await super().append(aggregate_type, aggregate_id, expected_sequence_number, events)


def _resumen_de(actividad_id: UUID, evaluacion_id: UUID) -> EvaluacionActivaResumen:
    return EvaluacionActivaResumen(
        estudiante_id=uuid4(),
        evaluacion_id=evaluacion_id,
        actividad_id=actividad_id,
        estado=EstadoEvaluacion.EN_CURSO,
        ultima_actividad_en=datetime.now(UTC),
    )


class TestCerrarActividadUseCase:
    async def test_cierra_actividad_sin_evaluaciones_activas(self):
        event_store = FakeEventStore()
        apertura, cierre = _fechas()
        actividad_id = await _crear_actividad(event_store, apertura, cierre)
        use_case = _use_case(event_store, FakeEvaluacionActivaQueryPort())

        actividad = await use_case.execute(actividad_id, docente_id=DOCENTE_DE_PRUEBA)

        assert actividad.cerrada_manualmente is True
        stream = await event_store.load(AGGREGATE_TYPE, actividad_id)
        assert len(stream) == 2
        assert stream[1].event_type == "ActividadEvaluativaCerrada"

    async def test_cierra_actividad_finaliza_en_cascada_evaluacion_en_curso(self):
        event_store = FakeEventStore()
        apertura, cierre = _fechas()
        actividad_id = await _crear_actividad(event_store, apertura, cierre)
        evaluacion_id = await _iniciar_evaluacion(event_store, actividad_id)
        resumen = EvaluacionActivaResumen(
            estudiante_id=uuid4(),
            evaluacion_id=evaluacion_id,
            actividad_id=actividad_id,
            estado=EstadoEvaluacion.EN_CURSO,
            ultima_actividad_en=datetime.now(UTC),
        )
        evaluacion_activa_query = FakeEvaluacionActivaQueryPort([resumen])
        use_case = _use_case(event_store, evaluacion_activa_query)

        await use_case.execute(actividad_id, docente_id=DOCENTE_DE_PRUEBA)

        stream_evaluacion = await event_store.load(AGGREGATE_TYPE_EVALUACION, evaluacion_id)
        assert stream_evaluacion[-1].event_type == "EvaluacionFinalizada"
        assert stream_evaluacion[-1].payload["actor"] == "sistema"

    async def test_ignora_evaluaciones_activas_de_otra_actividad(self):
        event_store = FakeEventStore()
        apertura, cierre = _fechas()
        actividad_id = await _crear_actividad(event_store, apertura, cierre)
        otra_actividad_id = uuid4()
        evaluacion_activa_query = FakeEvaluacionActivaQueryPort(
            [_resumen_activo(otra_actividad_id)]
        )
        use_case = _use_case(event_store, evaluacion_activa_query)

        actividad = await use_case.execute(actividad_id, docente_id=DOCENTE_DE_PRUEBA)

        assert actividad.cerrada_manualmente is True

    async def test_repetir_el_cierre_no_agrega_eventos_y_responde_bien(self):
        """`US-RT-03`: cerrar una actividad ya cerrada ya no falla (`ACT-DI-02`)."""
        event_store = FakeEventStore()
        apertura, cierre = _fechas()
        actividad_id = await _crear_actividad(event_store, apertura, cierre)
        use_case = _use_case(event_store, FakeEvaluacionActivaQueryPort())
        await use_case.execute(actividad_id, docente_id=DOCENTE_DE_PRUEBA)

        actividad = await use_case.execute(actividad_id, docente_id=DOCENTE_DE_PRUEBA)

        assert actividad.cerrada_manualmente is True
        stream = await event_store.load(AGGREGATE_TYPE, actividad_id)
        assert len(stream) == 2

    async def test_repetir_el_cierre_finaliza_lo_que_haya_quedado(self):
        event_store = FakeEventStore()
        apertura, cierre = _fechas()
        actividad_id = await _crear_actividad(event_store, apertura, cierre)
        sin_tocar = await _iniciar_evaluacion(event_store, actividad_id)
        query = FakeEvaluacionActivaQueryPort([_resumen_de(actividad_id, sin_tocar)])
        use_case = _use_case(event_store, query)
        await use_case.execute(actividad_id, docente_id=DOCENTE_DE_PRUEBA)
        stream = await event_store.load(AGGREGATE_TYPE_EVALUACION, sin_tocar)
        # Simula un cierre que dejó a la evaluación sin finalizar: se quita su evento de cierre.
        event_store._streams[(AGGREGATE_TYPE_EVALUACION, sin_tocar)] = stream[:-1]

        await use_case.execute(actividad_id, docente_id=DOCENTE_DE_PRUEBA)

        final = await event_store.load(AGGREGATE_TYPE_EVALUACION, sin_tocar)
        assert final[-1].event_type == "EvaluacionFinalizada"

    async def test_un_choque_de_concurrencia_no_corta_el_resto(self):
        """`US-RT-03`: antes el primer choque cortaba la cascada y devolvía 409."""
        event_store = _EventStoreQueChoca()
        apertura, cierre = _fechas()
        actividad_id = await _crear_actividad(event_store, apertura, cierre)
        evaluaciones = [await _iniciar_evaluacion(event_store, actividad_id) for _ in range(3)]
        event_store.choca_en = evaluaciones[0]
        query = FakeEvaluacionActivaQueryPort([_resumen_de(actividad_id, e) for e in evaluaciones])
        use_case = _use_case(event_store, query)

        await use_case.execute(actividad_id, docente_id=DOCENTE_DE_PRUEBA)

        finales = [
            (await event_store.load(AGGREGATE_TYPE_EVALUACION, e))[-1].event_type
            for e in evaluaciones
        ]
        assert finales == ["EvaluacionIniciada", "EvaluacionFinalizada", "EvaluacionFinalizada"]

    async def test_rechaza_actividad_inexistente(self):
        event_store = FakeEventStore()
        use_case = _use_case(event_store, FakeEvaluacionActivaQueryPort())

        with pytest.raises(ActividadNoExiste):
            await use_case.execute(uuid4(), docente_id=DOCENTE_DE_PRUEBA)

    async def test_dispara_notificacion_de_cierre_con_materia_y_titulo(self):
        event_store = FakeEventStore()
        apertura, cierre = _fechas()
        materia_id = uuid4()
        comision_a = uuid4()
        actividad_id = await _crear_actividad(
            event_store,
            apertura,
            cierre,
            materia_id=materia_id,
            titulo="Parcial 1",
            comisiones_ids=[comision_a],
        )
        materia_consulta = FakeMateriaConsultaPort()
        materia_consulta.materias[materia_id] = MateriaDTO(id=materia_id, nombre="Materia X")
        notificacion = FakeNotificacionPort()
        use_case = _use_case(
            event_store,
            FakeEvaluacionActivaQueryPort(),
            materia_consulta=materia_consulta,
            notificacion=notificacion,
        )

        await use_case.execute(actividad_id, docente_id=DOCENTE_DE_PRUEBA)

        assert len(notificacion.cierres) == 1
        cierre_notificado = notificacion.cierres[0]
        assert cierre_notificado["actividad_id"] == actividad_id
        assert cierre_notificado["materia_id"] == materia_id
        assert cierre_notificado["materia_nombre"] == "Materia X"
        assert cierre_notificado["titulo"] == "Parcial 1"
        assert cierre_notificado["comisiones_ids"] == [comision_a]

    async def test_no_vuelve_a_notificar_si_ya_estaba_cerrada(self):
        event_store = FakeEventStore()
        apertura, cierre = _fechas()
        actividad_id = await _crear_actividad(event_store, apertura, cierre)
        notificacion = FakeNotificacionPort()
        use_case = _use_case(
            event_store, FakeEvaluacionActivaQueryPort(), notificacion=notificacion
        )
        await use_case.execute(actividad_id, docente_id=DOCENTE_DE_PRUEBA)

        await use_case.execute(actividad_id, docente_id=DOCENTE_DE_PRUEBA)

        assert len(notificacion.cierres) == 1
