from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from src.actividad_evaluativa.entities.errors import (
    ActividadNoExiste,
    ActividadSinPreguntasSuficientes,
    ComisionCerrada,
    ConcurrenciaOptimistaError,
    EstudianteFueraDeLaActividad,
    EstudianteNoExiste,
    FueraDePeriodo,
)
from src.actividad_evaluativa.entities.evaluacion import EstadoEvaluacion, Evaluacion
from src.actividad_evaluativa.entities.ports.event_store_port import (
    EventoAlmacenado,
    EventoParaAlmacenar,
)
from src.actividad_evaluativa.use_cases.crear_actividad_periodo_abierto import AGGREGATE_TYPE
from src.actividad_evaluativa.use_cases.iniciar_evaluacion import (
    AGGREGATE_TYPE_EVALUACION,
    IniciarEvaluacionUseCase,
)
from tests._reloj import RelojDePrueba
from tests.unit.inc3._fakes import (
    COMISION_DE_PRUEBA,
    FakeEstudianteConsultaPort,
    FakeEventStore,
    FakePreguntaConsultaPort,
)


def _use_case(
    estudiante_consulta: FakeEstudianteConsultaPort,
    pregunta_consulta: FakePreguntaConsultaPort,
    event_store: FakeEventStore,
) -> IniciarEvaluacionUseCase:
    return IniciarEvaluacionUseCase(
        estudiante_consulta, pregunta_consulta, event_store, RelojDePrueba()
    )


async def _actividad_vigente(
    event_store: FakeEventStore,
    materia_id: object,
    cantidad_preguntas: int = 10,
    unidad: str | None = None,
    tema: str | None = None,
) -> object:
    actividad_id = uuid4()
    apertura = datetime.now(UTC) - timedelta(days=1)
    cierre = apertura + timedelta(days=7)
    await event_store.append(
        AGGREGATE_TYPE,
        actividad_id,
        0,
        [
            _evento_actividad_creada(
                actividad_id, materia_id, apertura, cierre, cantidad_preguntas, unidad, tema
            )
        ],
    )
    return actividad_id


def _evento_actividad_creada(
    actividad_id, materia_id, apertura, cierre, cantidad_preguntas, unidad=None, tema=None
):
    return EventoParaAlmacenar(
        event_type="ActividadEvaluativaCreada",
        payload={
            "actividad_id": str(actividad_id),
            "materia_id": str(materia_id),
            "fecha_apertura": apertura.isoformat(),
            "fecha_cierre": cierre.isoformat(),
            "cantidad_preguntas": cantidad_preguntas,
            "cantidad_intentos_permitidos": 1,
            "comisiones_ids": [str(COMISION_DE_PRUEBA)],
            "unidad_tematica": unidad,
            "tema": tema,
            "ocurrido_en": apertura.isoformat(),
        },
    )


class _EventStoreConCarreraSimulada(FakeEventStore):
    """Simula que otra invocación concurrente gana la carrera al insertar el primer evento.

    En el primer `append` sobre un stream `Evaluacion` nuevo (`expected_sequence_number == 0`),
    inserta directamente un `EvaluacionIniciada` "ganador" (mismo `aggregate_id`, deterministic
    por `Evaluacion.id_para`) y levanta `ConcurrenciaOptimistaError` para esa invocación —
    mismo efecto observable que la violación real del índice único de Postgres (`US-ADJ-11`).
    """

    def __init__(self) -> None:
        super().__init__()
        self.evaluacion_ganadora_id: object | None = None

    async def append(self, aggregate_type, aggregate_id, expected_sequence_number, events):
        if aggregate_type == AGGREGATE_TYPE_EVALUACION and expected_sequence_number == 0:
            self.evaluacion_ganadora_id = aggregate_id
            clave = (aggregate_type, aggregate_id)
            self._streams[clave] = [
                EventoAlmacenado(
                    sequence_number=1,
                    event_type=events[0].event_type,
                    payload=events[0].payload,
                    occurred_at=datetime.now(UTC),
                )
            ]
            raise ConcurrenciaOptimistaError(aggregate_type, aggregate_id, 0, 1)
        await super().append(aggregate_type, aggregate_id, expected_sequence_number, events)


class TestIniciarEvaluacionUseCase:
    async def test_rechaza_con_409_si_hay_menos_preguntas_activas_que_las_que_sortea(self):
        """`US-RT-01`: antes fallaba con `ValueError` de `random.sample` (500)."""
        materia_id, estudiante_id = uuid4(), uuid4()
        event_store = FakeEventStore()
        actividad_id = await _actividad_vigente(event_store, materia_id, cantidad_preguntas=5)
        pregunta_consulta = FakePreguntaConsultaPort()
        pregunta_consulta.ids_activas[materia_id] = [uuid4() for _ in range(4)]
        estudiante_consulta = FakeEstudianteConsultaPort()
        estudiante_consulta.estudiantes.add(estudiante_id)
        use_case = _use_case(estudiante_consulta, pregunta_consulta, event_store)

        with pytest.raises(ActividadSinPreguntasSuficientes) as error:
            await use_case.execute(actividad_id, estudiante_id)

        assert (error.value.solicitadas, error.value.disponibles) == (5, 4)
        assert await event_store.load(AGGREGATE_TYPE_EVALUACION, uuid4()) == []

    async def test_crea_evaluacion_con_set_aleatorio(self):
        materia_id, estudiante_id = uuid4(), uuid4()
        event_store = FakeEventStore()
        actividad_id = await _actividad_vigente(event_store, materia_id, cantidad_preguntas=3)
        pregunta_consulta = FakePreguntaConsultaPort()
        pregunta_consulta.ids_activas[materia_id] = [uuid4() for _ in range(10)]
        estudiante_consulta = FakeEstudianteConsultaPort()
        estudiante_consulta.estudiantes.add(estudiante_id)
        use_case = _use_case(estudiante_consulta, pregunta_consulta, event_store)

        evaluacion, creada = await use_case.execute(actividad_id, estudiante_id)

        assert creada is True
        assert evaluacion.estado == EstadoEvaluacion.EN_CURSO
        assert len(evaluacion.preguntas_asignadas) == 3
        ids_asignados = {p.pregunta_id for p in evaluacion.preguntas_asignadas}
        assert ids_asignados.issubset(set(pregunta_consulta.ids_activas[materia_id]))

        stream = await event_store.load(AGGREGATE_TYPE_EVALUACION, evaluacion.id)
        assert len(stream) == 1
        assert stream[0].event_type == "EvaluacionIniciada"

    async def test_actividad_restringida_a_tema_samplea_solo_de_ese_tema(self):
        materia_id, estudiante_id = uuid4(), uuid4()
        event_store = FakeEventStore()
        actividad_id = await _actividad_vigente(
            event_store, materia_id, cantidad_preguntas=3, tema="Cohesión"
        )
        pregunta_consulta = FakePreguntaConsultaPort()
        # Preguntas de otros temas — no deberían aparecer en el set asignado.
        pregunta_consulta.ids_activas[materia_id] = [uuid4() for _ in range(10)]
        ids_del_tema = [uuid4() for _ in range(5)]
        pregunta_consulta.ids_activas_por_tema[(materia_id, "Cohesión")] = ids_del_tema
        estudiante_consulta = FakeEstudianteConsultaPort()
        estudiante_consulta.estudiantes.add(estudiante_id)
        use_case = _use_case(estudiante_consulta, pregunta_consulta, event_store)

        evaluacion, _creada = await use_case.execute(actividad_id, estudiante_id)

        ids_asignados = {p.pregunta_id for p in evaluacion.preguntas_asignadas}
        assert ids_asignados.issubset(set(ids_del_tema))

    async def test_actividad_restringida_a_unidad_y_tema_combinados_samplea_solo_de_esa_combinacion(
        self,
    ):
        materia_id, estudiante_id = uuid4(), uuid4()
        event_store = FakeEventStore()
        actividad_id = await _actividad_vigente(
            event_store,
            materia_id,
            cantidad_preguntas=2,
            unidad="Principios de Diseño",
            tema="Cohesión",
        )
        pregunta_consulta = FakePreguntaConsultaPort()
        # Preguntas de "Cohesión" en otra unidad — no deberían aparecer en el set asignado.
        pregunta_consulta.ids_activas_por_tema[(materia_id, "Cohesión")] = [
            uuid4() for _ in range(10)
        ]
        ids_de_la_combinacion = [uuid4() for _ in range(4)]
        pregunta_consulta.ids_activas_por_unidad_tema[
            (materia_id, "Principios de Diseño", "Cohesión")
        ] = ids_de_la_combinacion
        estudiante_consulta = FakeEstudianteConsultaPort()
        estudiante_consulta.estudiantes.add(estudiante_id)
        use_case = _use_case(estudiante_consulta, pregunta_consulta, event_store)

        evaluacion, _creada = await use_case.execute(actividad_id, estudiante_id)

        ids_asignados = {p.pregunta_id for p in evaluacion.preguntas_asignadas}
        assert ids_asignados.issubset(set(ids_de_la_combinacion))

    async def test_reconexion_es_idempotente_sin_nuevo_set(self):
        materia_id, estudiante_id = uuid4(), uuid4()
        event_store = FakeEventStore()
        actividad_id = await _actividad_vigente(event_store, materia_id, cantidad_preguntas=3)
        pregunta_consulta = FakePreguntaConsultaPort()
        pregunta_consulta.ids_activas[materia_id] = [uuid4() for _ in range(10)]
        estudiante_consulta = FakeEstudianteConsultaPort()
        estudiante_consulta.estudiantes.add(estudiante_id)
        use_case = _use_case(estudiante_consulta, pregunta_consulta, event_store)

        primera, primera_creada = await use_case.execute(actividad_id, estudiante_id)
        segunda, segunda_creada = await use_case.execute(actividad_id, estudiante_id)

        assert primera_creada is True
        assert segunda_creada is False
        assert segunda.id == primera.id
        assert segunda.preguntas_asignadas == primera.preguntas_asignadas

        stream = await event_store.load(AGGREGATE_TYPE_EVALUACION, primera.id)
        assert len(stream) == 1

    async def test_dos_estudiantes_reciben_sets_propios(self):
        materia_id = uuid4()
        event_store = FakeEventStore()
        actividad_id = await _actividad_vigente(event_store, materia_id, cantidad_preguntas=5)
        pregunta_consulta = FakePreguntaConsultaPort()
        pregunta_consulta.ids_activas[materia_id] = [uuid4() for _ in range(10)]
        estudiante_consulta = FakeEstudianteConsultaPort()
        estudiante_1, estudiante_2 = uuid4(), uuid4()
        estudiante_consulta.estudiantes.update({estudiante_1, estudiante_2})
        use_case = _use_case(estudiante_consulta, pregunta_consulta, event_store)

        evaluacion_1, _ = await use_case.execute(actividad_id, estudiante_1)
        evaluacion_2, _ = await use_case.execute(actividad_id, estudiante_2)

        assert evaluacion_1.id != evaluacion_2.id
        assert evaluacion_1.estudiante_id == estudiante_1
        assert evaluacion_2.estudiante_id == estudiante_2

    async def test_rechaza_estudiante_inexistente(self):
        materia_id, estudiante_id = uuid4(), uuid4()
        event_store = FakeEventStore()
        actividad_id = await _actividad_vigente(event_store, materia_id)
        pregunta_consulta = FakePreguntaConsultaPort()
        estudiante_consulta = FakeEstudianteConsultaPort()
        use_case = _use_case(estudiante_consulta, pregunta_consulta, event_store)

        with pytest.raises(EstudianteNoExiste):
            await use_case.execute(actividad_id, estudiante_id)

    async def test_rechaza_actividad_inexistente(self):
        estudiante_id = uuid4()
        event_store = FakeEventStore()
        pregunta_consulta = FakePreguntaConsultaPort()
        estudiante_consulta = FakeEstudianteConsultaPort()
        estudiante_consulta.estudiantes.add(estudiante_id)
        use_case = _use_case(estudiante_consulta, pregunta_consulta, event_store)

        with pytest.raises(ActividadNoExiste):
            await use_case.execute(uuid4(), estudiante_id)

    async def test_rechaza_antes_de_la_apertura(self):
        materia_id, estudiante_id = uuid4(), uuid4()
        event_store = FakeEventStore()
        actividad_id = uuid4()
        apertura = datetime.now(UTC) + timedelta(days=1)
        cierre = apertura + timedelta(days=7)
        await event_store.append(
            AGGREGATE_TYPE,
            actividad_id,
            0,
            [_evento_actividad_creada(actividad_id, materia_id, apertura, cierre, 10)],
        )
        pregunta_consulta = FakePreguntaConsultaPort()
        estudiante_consulta = FakeEstudianteConsultaPort()
        estudiante_consulta.estudiantes.add(estudiante_id)
        use_case = _use_case(estudiante_consulta, pregunta_consulta, event_store)

        with pytest.raises(FueraDePeriodo):
            await use_case.execute(actividad_id, estudiante_id)

    async def test_carrera_al_iniciar_devuelve_la_evaluacion_de_la_invocacion_que_gano(self):
        """US-ADJ-11 (2do hallazgo) — dos invocaciones concurrentes del mismo Estudiante sobre

        la misma Actividad no deben fallar: la que pierde la carrera de `append` debe releer y
        devolver la `Evaluacion` que ya quedó persistida, no propagar `ConcurrenciaOptimistaError`.
        """
        materia_id, estudiante_id = uuid4(), uuid4()
        event_store = _EventStoreConCarreraSimulada()
        actividad_id = await _actividad_vigente(event_store, materia_id, cantidad_preguntas=3)
        pregunta_consulta = FakePreguntaConsultaPort()
        pregunta_consulta.ids_activas[materia_id] = [uuid4() for _ in range(10)]
        estudiante_consulta = FakeEstudianteConsultaPort()
        estudiante_consulta.estudiantes.add(estudiante_id)
        use_case = _use_case(estudiante_consulta, pregunta_consulta, event_store)

        evaluacion, creada = await use_case.execute(actividad_id, estudiante_id)

        assert creada is False
        assert evaluacion.estado == EstadoEvaluacion.EN_CURSO
        # La Evaluacion devuelta es la que "ganó" la carrera simulada, no la de esta invocación.
        assert event_store.evaluacion_ganadora_id == evaluacion.id

    async def test_rechaza_actividad_cerrada_manualmente_aunque_este_dentro_de_la_ventana(self):
        """US-ADJ-11 — cerrar manualmente (US-3.3.2) debe bloquear también nuevos inicios,

        no solo finalizar en cascada las Evaluacion EnCurso existentes.
        """
        materia_id, estudiante_id = uuid4(), uuid4()
        event_store = FakeEventStore()
        actividad_id = await _actividad_vigente(event_store, materia_id)
        await event_store.append(
            AGGREGATE_TYPE,
            actividad_id,
            1,
            [
                EventoParaAlmacenar(
                    event_type="ActividadEvaluativaCerrada",
                    payload={
                        "actividad_id": str(actividad_id),
                        "ocurrido_en": datetime.now(UTC).isoformat(),
                    },
                )
            ],
        )
        pregunta_consulta = FakePreguntaConsultaPort()
        estudiante_consulta = FakeEstudianteConsultaPort()
        estudiante_consulta.estudiantes.add(estudiante_id)
        use_case = _use_case(estudiante_consulta, pregunta_consulta, event_store)

        with pytest.raises(FueraDePeriodo):
            await use_case.execute(actividad_id, estudiante_id)

    async def test_rechaza_despues_del_cierre(self):
        materia_id, estudiante_id = uuid4(), uuid4()
        event_store = FakeEventStore()
        actividad_id = uuid4()
        cierre = datetime.now(UTC) - timedelta(days=1)
        apertura = cierre - timedelta(days=7)
        await event_store.append(
            AGGREGATE_TYPE,
            actividad_id,
            0,
            [_evento_actividad_creada(actividad_id, materia_id, apertura, cierre, 10)],
        )
        pregunta_consulta = FakePreguntaConsultaPort()
        estudiante_consulta = FakeEstudianteConsultaPort()
        estudiante_consulta.estudiantes.add(estudiante_id)
        use_case = _use_case(estudiante_consulta, pregunta_consulta, event_store)

        with pytest.raises(FueraDePeriodo):
            await use_case.execute(actividad_id, estudiante_id)


class TestComisionCerrada:
    async def test_el_estudiante_de_una_comision_cerrada_no_inicia(self):
        materia_id, estudiante_id = uuid4(), uuid4()
        event_store = FakeEventStore()
        actividad_id = await _actividad_vigente(event_store, materia_id, cantidad_preguntas=3)
        pregunta_consulta = FakePreguntaConsultaPort()
        pregunta_consulta.ids_activas[materia_id] = [uuid4() for _ in range(10)]
        estudiante_consulta = FakeEstudianteConsultaPort()
        estudiante_consulta.estudiantes.add(estudiante_id)
        estudiante_consulta.estudiantes_con_comision_cerrada.add(estudiante_id)
        use_case = _use_case(estudiante_consulta, pregunta_consulta, event_store)

        with pytest.raises(ComisionCerrada):
            await use_case.execute(actividad_id, estudiante_id)

    async def test_retomar_una_evaluacion_ya_iniciada_no_se_bloquea(self):
        materia_id, estudiante_id = uuid4(), uuid4()
        event_store = FakeEventStore()
        actividad_id = await _actividad_vigente(event_store, materia_id, cantidad_preguntas=3)
        pregunta_consulta = FakePreguntaConsultaPort()
        pregunta_consulta.ids_activas[materia_id] = [uuid4() for _ in range(10)]
        estudiante_consulta = FakeEstudianteConsultaPort()
        estudiante_consulta.estudiantes.add(estudiante_id)
        use_case = _use_case(estudiante_consulta, pregunta_consulta, event_store)
        await use_case.execute(actividad_id, estudiante_id)
        estudiante_consulta.estudiantes_con_comision_cerrada.add(estudiante_id)

        evaluacion, creada = await use_case.execute(actividad_id, estudiante_id)

        assert creada is False


class TestSoloRindenLosDeLaComision:
    """`US-RT-02`: una actividad la rinden solo los estudiantes de sus comisiones."""

    async def _contexto(self, comision_estudiante, *, cerrar_antes: bool = False):
        materia_id, estudiante_id = uuid4(), uuid4()
        event_store = FakeEventStore()
        if cerrar_antes:
            apertura = datetime.now(UTC) - timedelta(days=9)
            cierre = apertura + timedelta(days=1)
        else:
            apertura = datetime.now(UTC) - timedelta(days=1)
            cierre = apertura + timedelta(days=7)
        actividad_id = uuid4()
        await event_store.append(
            AGGREGATE_TYPE,
            actividad_id,
            0,
            [_evento_actividad_creada(actividad_id, materia_id, apertura, cierre, 2)],
        )
        preguntas = FakePreguntaConsultaPort()
        preguntas.ids_activas[materia_id] = [uuid4() for _ in range(3)]
        estudiantes = FakeEstudianteConsultaPort()
        estudiantes.estudiantes.add(estudiante_id)
        if comision_estudiante is None:
            estudiantes.estudiantes_sin_comision.add(estudiante_id)
        else:
            estudiantes.comisiones_por_estudiante[estudiante_id] = comision_estudiante
        return (
            actividad_id,
            estudiante_id,
            _use_case(estudiantes, preguntas, event_store),
            event_store,
        )

    async def test_el_de_la_comision_inicia(self):
        actividad_id, estudiante_id, caso, _ = await self._contexto(COMISION_DE_PRUEBA)

        _, creada = await caso.execute(actividad_id, estudiante_id)

        assert creada is True

    @pytest.mark.parametrize("comision", [uuid4(), None])
    async def test_otra_comision_o_ninguna_recibe_403_y_no_crea_nada(self, comision):
        actividad_id, estudiante_id, caso, store = await self._contexto(comision)

        with pytest.raises(EstudianteFueraDeLaActividad):
            await caso.execute(actividad_id, estudiante_id)

        evaluacion_id = Evaluacion.id_para(actividad_id, estudiante_id)
        assert await store.load(AGGREGATE_TYPE_EVALUACION, evaluacion_id) == []

    async def test_quien_no_corresponde_no_se_entera_del_periodo(self):
        actividad_id, estudiante_id, caso, _ = await self._contexto(uuid4(), cerrar_antes=True)

        with pytest.raises(EstudianteFueraDeLaActividad):
            await caso.execute(actividad_id, estudiante_id)

    async def test_no_retoma_una_evaluacion_de_una_actividad_ajena(self):
        actividad_id, estudiante_id, caso, store = await self._contexto(COMISION_DE_PRUEBA)
        await caso.execute(actividad_id, estudiante_id)
        estudiantes = FakeEstudianteConsultaPort()
        estudiantes.estudiantes.add(estudiante_id)
        estudiantes.comisiones_por_estudiante[estudiante_id] = uuid4()
        ajeno = _use_case(estudiantes, FakePreguntaConsultaPort(), store)

        with pytest.raises(EstudianteFueraDeLaActividad):
            await ajeno.execute(actividad_id, estudiante_id)
