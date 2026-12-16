"""`ObtenerConstanciaEvaluacionUseCase`: arma el documento con la revisión y los datos que la rodean."""

from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest

from src.actividad_evaluativa.entities.constancia import ConstanciaEvaluacion
from src.actividad_evaluativa.entities.errors import (
    ActividadNoExiste,
    EvaluacionNoExiste,
    EvaluacionNoFinalizada,
)
from src.actividad_evaluativa.entities.evaluacion import Evaluacion
from src.actividad_evaluativa.entities.ports.actividad_query_port import (
    ActividadQueryPort,
    ActividadResumen,
)
from src.actividad_evaluativa.entities.ports.constancia_pdf_port import ConstanciaPdfPort
from src.actividad_evaluativa.entities.ports.estudiante_consulta_port import DatosEstudiante
from src.actividad_evaluativa.entities.ports.event_store_port import EventoParaAlmacenar
from src.actividad_evaluativa.entities.ports.materia_consulta_port import MateriaDTO
from src.actividad_evaluativa.entities.ports.pregunta_consulta_port import DetalleCorreccionPregunta
from src.actividad_evaluativa.use_cases.obtener_constancia_evaluacion import (
    ObtenerConstanciaEvaluacionUseCase,
)
from src.actividad_evaluativa.use_cases.obtener_encabezado_de_constancia import (
    ObtenerEncabezadoDeConstanciaUseCase,
)
from src.actividad_evaluativa.use_cases.obtener_revision_evaluacion import (
    AGGREGATE_TYPE_EVALUACION,
    ObtenerRevisionEvaluacionUseCase,
)
from src.shared.entities.hora_argentina import SIN_DATO
from tests._reloj import RelojDePrueba
from tests.unit.inc3._fakes import (
    FakeComisionConsultaPort,
    FakeEstudianteConsultaPort,
    FakeEventStore,
    FakeMateriaConsultaPort,
    FakePreguntaConsultaPort,
)

pytestmark = pytest.mark.historia("US-MF-03")

AHORA = datetime(2026, 8, 9, 17, 40, tzinfo=UTC)


class _Actividades(ActividadQueryPort):
    """Devuelve la actividad que se le cargue, o `None`."""

    def __init__(self) -> None:
        self.por_id: dict[UUID, ActividadResumen] = {}

    async def listar_por_materia(self, materia_id):
        return []

    async def obtener(self, actividad_id):
        return self.por_id.get(actividad_id)


class _Generador(ConstanciaPdfPort):
    """Registra lo que se le pide dibujar y devuelve unos bytes fijos."""

    def __init__(self) -> None:
        self.recibidas: list[ConstanciaEvaluacion] = []

    async def generar(self, constancia):
        self.recibidas.append(constancia)
        return b"%PDF-falso"


class _Escenario:
    def __init__(self) -> None:
        self.event_store = FakeEventStore()
        self.actividades = _Actividades()
        self.materias = FakeMateriaConsultaPort()
        self.estudiantes = FakeEstudianteConsultaPort()
        self.comisiones = FakeComisionConsultaPort()
        self.preguntas = FakePreguntaConsultaPort()
        self.generador = _Generador()
        self.use_case = ObtenerConstanciaEvaluacionUseCase(
            ObtenerRevisionEvaluacionUseCase(self.preguntas, self.event_store),
            ObtenerEncabezadoDeConstanciaUseCase(
                self.actividades, self.materias, self.estudiantes, self.comisiones
            ),
            self.generador,
            RelojDePrueba(AHORA),
        )
        self.materia_id, self.comision_id = uuid4(), uuid4()
        self.materias.materias[self.materia_id] = MateriaDTO(self.materia_id, "Ingeniería")
        self.comisiones.horarios[self.comision_id] = "Lunes 18 a 20"

    async def evaluacion(self, *, finalizada: bool = True, titulo: str = "Autoevaluación Unidad 1"):
        actividad_id, estudiante_id, pregunta_id = uuid4(), uuid4(), uuid4()
        evaluacion_id = Evaluacion.id_para(actividad_id, estudiante_id)
        ahora = AHORA
        self.actividades.por_id[actividad_id] = ActividadResumen(
            actividad_id,
            self.materia_id,
            titulo,
            ahora,
            ahora,
            1,
            1,
            False,
            0,
            1,
            comisiones_ids=frozenset({self.comision_id}),
        )
        self.estudiantes.comisiones_por_estudiante[estudiante_id] = self.comision_id
        self.estudiantes.datos_por_estudiante[estudiante_id] = DatosEstudiante(
            "María González", "maria@ejemplo.edu.ar"
        )
        self.preguntas.detalles[pregunta_id] = DetalleCorreccionPregunta(
            texto="¿Es verdadero?",
            contenido_correcto={"valor": False},
            opciones=None,
            como_texto=lambda contenido: "Verdadero" if contenido["valor"] else "Falso",
        )
        eventos = [
            EventoParaAlmacenar(
                "EvaluacionIniciada",
                {
                    "evaluacion_id": str(evaluacion_id),
                    "actividad_id": str(actividad_id),
                    "estudiante_id": str(estudiante_id),
                    "preguntas_asignadas": [{"pregunta_id": str(pregunta_id), "orden": 0}],
                    "ocurrido_en": "2026-08-09T15:00:00+00:00",
                },
            ),
            EventoParaAlmacenar(
                "RespuestaRegistrada",
                {
                    "respuesta_id": str(uuid4()),
                    "evaluacion_id": str(evaluacion_id),
                    "pregunta_id": str(pregunta_id),
                    "numero_intento": 1,
                    "contenido": {"valor": True},
                    "es_correcta": False,
                    "ocurrido_en": "2026-08-09T15:10:00+00:00",
                },
            ),
        ]
        if finalizada:
            eventos.append(
                EventoParaAlmacenar(
                    "EvaluacionFinalizada",
                    {
                        "evaluacion_id": str(evaluacion_id),
                        "actor": "estudiante",
                        "ocurrido_en": "2026-08-09T17:32:00+00:00",
                    },
                )
            )
        await self.event_store.append(AGGREGATE_TYPE_EVALUACION, evaluacion_id, 0, eventos)
        return evaluacion_id, estudiante_id, actividad_id


async def test_devuelve_el_pdf_con_el_nombre_del_archivo():
    escenario = _Escenario()
    evaluacion_id, estudiante_id, _ = await escenario.evaluacion()

    constancia = await escenario.use_case.execute(evaluacion_id, estudiante_id)

    assert constancia.contenido == b"%PDF-falso"
    assert constancia.nombre_archivo == "evaluacion-autoevaluacion-unidad-1.pdf"


async def test_arma_el_encabezado_con_los_datos_de_cada_contexto():
    escenario = _Escenario()
    evaluacion_id, estudiante_id, _ = await escenario.evaluacion()

    await escenario.use_case.execute(evaluacion_id, estudiante_id)

    [dibujada] = escenario.generador.recibidas
    assert dibujada.evaluacion_id == evaluacion_id
    assert (dibujada.estudiante, dibujada.email) == ("María González", "maria@ejemplo.edu.ar")
    assert (dibujada.materia, dibujada.comision) == ("Ingeniería", "Lunes 18 a 20")
    assert dibujada.actividad == "Autoevaluación Unidad 1"
    assert dibujada.finalizada == "09/08/2026 14:32"
    assert dibujada.generada == "09/08/2026 14:40"
    assert (dibujada.cantidad_correctas, dibujada.cantidad_preguntas) == (0, 1)
    [pregunta] = dibujada.preguntas
    assert (pregunta.respuesta, pregunta.respuesta_correcta) == ("Verdadero", "Falso")


async def test_sin_datos_del_estudiante_o_de_la_materia_imprime_guion():
    escenario = _Escenario()
    evaluacion_id, estudiante_id, _ = await escenario.evaluacion()
    escenario.estudiantes.datos_por_estudiante.clear()
    escenario.materias.materias.clear()

    await escenario.use_case.execute(evaluacion_id, estudiante_id)

    [dibujada] = escenario.generador.recibidas
    assert (dibujada.estudiante, dibujada.email) == (SIN_DATO, SIN_DATO)
    assert (dibujada.materia, dibujada.comision) == (SIN_DATO, SIN_DATO)


async def test_sin_comision_o_sin_horario_imprime_guion():
    escenario = _Escenario()
    evaluacion_id, estudiante_id, _ = await escenario.evaluacion()
    escenario.comisiones.horarios.clear()

    await escenario.use_case.execute(evaluacion_id, estudiante_id)

    assert escenario.generador.recibidas[0].comision == SIN_DATO


async def test_la_evaluacion_de_otro_estudiante_no_existe():
    escenario = _Escenario()
    evaluacion_id, _, _ = await escenario.evaluacion()

    with pytest.raises(EvaluacionNoExiste):
        await escenario.use_case.execute(evaluacion_id, uuid4())
    assert escenario.generador.recibidas == []


async def test_una_evaluacion_inexistente_no_existe():
    escenario = _Escenario()

    with pytest.raises(EvaluacionNoExiste):
        await escenario.use_case.execute(uuid4(), uuid4())


async def test_una_evaluacion_sin_finalizar_se_rechaza():
    escenario = _Escenario()
    evaluacion_id, estudiante_id, _ = await escenario.evaluacion(finalizada=False)

    with pytest.raises(EvaluacionNoFinalizada):
        await escenario.use_case.execute(evaluacion_id, estudiante_id)
    assert escenario.generador.recibidas == []


async def test_si_la_actividad_ya_no_existe_se_rechaza():
    escenario = _Escenario()
    evaluacion_id, estudiante_id, actividad_id = await escenario.evaluacion()
    del escenario.actividades.por_id[actividad_id]

    with pytest.raises(ActividadNoExiste):
        await escenario.use_case.execute(evaluacion_id, estudiante_id)
