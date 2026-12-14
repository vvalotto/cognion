from datetime import UTC, datetime, timedelta
from uuid import uuid4

from src.actividad_evaluativa.entities.ports.materia_consulta_port import MateriaDTO
from src.actividad_evaluativa.interface_adapters.controllers.actividades_controller import (
    ActividadesController,
)
from src.actividad_evaluativa.use_cases.cerrar_actividad import CerrarActividadUseCase
from src.actividad_evaluativa.use_cases.crear_actividad_periodo_abierto import (
    CrearActividadPeriodoAbiertoUseCase,
)
from src.actividad_evaluativa.use_cases.finalizar_evaluacion import FinalizarEvaluacionUseCase
from src.actividad_evaluativa.use_cases.modificar_periodo_disponibilidad import (
    ModificarPeriodoDisponibilidadUseCase,
)
from src.actividad_evaluativa.use_cases.modificar_titulo_actividad import (
    ModificarTituloActividadUseCase,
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
    FakePreguntaConsultaPort,
)
from tests.unit.inc3.test_modificar_periodo_disponibilidad_use_case import (
    FakeEvaluacionActivaQueryPort,
    _crear_actividad,
)


def _controller(event_store: FakeEventStore | None = None) -> ActividadesController:
    event_store = event_store or FakeEventStore()
    materia_consulta = FakeMateriaConsultaPort()
    pregunta_consulta = FakePreguntaConsultaPort()
    return ActividadesController(
        CrearActividadPeriodoAbiertoUseCase(
            materia_consulta,
            pregunta_consulta,
            event_store,
            FakeNotificacionPort(),
            VerificarAutorizacionComisionService(FakeComisionConsultaPort()),
            RelojDePrueba(),
        ),
        ModificarPeriodoDisponibilidadUseCase(
            event_store,
            FakeEvaluacionActivaQueryPort(),
            FakeComisionConsultaPort(),
            RelojDePrueba(),
        ),
        CerrarActividadUseCase(
            event_store,
            FakeEvaluacionActivaQueryPort(),
            FinalizarEvaluacionUseCase(event_store, RelojDePrueba()),
            materia_consulta,
            FakeNotificacionPort(),
            VerificarAutorizacionComisionService(FakeComisionConsultaPort()),
            RelojDePrueba(),
        ),
        ModificarTituloActividadUseCase(event_store, FakeComisionConsultaPort(), RelojDePrueba()),
    )


class TestActividadesController:
    async def test_crear_actividad_delega_al_use_case(self):
        materia_id = uuid4()
        materia_consulta = FakeMateriaConsultaPort()
        materia_consulta.materias[materia_id] = MateriaDTO(id=materia_id, nombre="Materia")
        pregunta_consulta = FakePreguntaConsultaPort()
        pregunta_consulta.conteos[materia_id] = 20
        event_store = FakeEventStore()
        controller = ActividadesController(
            CrearActividadPeriodoAbiertoUseCase(
                materia_consulta,
                pregunta_consulta,
                event_store,
                FakeNotificacionPort(),
                VerificarAutorizacionComisionService(FakeComisionConsultaPort()),
                RelojDePrueba(),
            ),
            ModificarPeriodoDisponibilidadUseCase(
                event_store,
                FakeEvaluacionActivaQueryPort(),
                FakeComisionConsultaPort(),
                RelojDePrueba(),
            ),
            CerrarActividadUseCase(
                event_store,
                FakeEvaluacionActivaQueryPort(),
                FinalizarEvaluacionUseCase(event_store, RelojDePrueba()),
                materia_consulta,
                FakeNotificacionPort(),
                VerificarAutorizacionComisionService(FakeComisionConsultaPort()),
                RelojDePrueba(),
            ),
            ModificarTituloActividadUseCase(
                event_store, FakeComisionConsultaPort(), RelojDePrueba()
            ),
        )
        apertura = datetime.now(UTC)
        cierre = apertura + timedelta(days=7)

        actividad = await controller.crear_actividad(
            materia_id,
            apertura,
            cierre,
            10,
            1,
            comisiones_ids=frozenset({uuid4()}),
            docente_id=DOCENTE_DE_PRUEBA,
        )

        assert actividad.materia_id == materia_id
        assert actividad.cantidad_preguntas == 10

    async def test_modificar_periodo_disponibilidad_delega_al_use_case(self):
        event_store = FakeEventStore()
        apertura = datetime.now(UTC)
        cierre = apertura + timedelta(days=7)
        actividad_id = await _crear_actividad(event_store, apertura, cierre)
        controller = _controller(event_store)
        nueva_fecha_cierre = cierre + timedelta(days=3)

        actividad = await controller.modificar_periodo_disponibilidad(
            actividad_id, nueva_fecha_cierre, docente_id=DOCENTE_DE_PRUEBA
        )

        assert actividad.fecha_cierre == nueva_fecha_cierre

    async def test_cerrar_actividad_delega_al_use_case(self):
        event_store = FakeEventStore()
        apertura = datetime.now(UTC)
        cierre = apertura + timedelta(days=7)
        actividad_id = await _crear_actividad(event_store, apertura, cierre)
        controller = _controller(event_store)

        actividad = await controller.cerrar_actividad(actividad_id, docente_id=DOCENTE_DE_PRUEBA)

        assert actividad.cerrada_manualmente is True

    async def test_modificar_titulo_delega_al_use_case(self):
        event_store = FakeEventStore()
        apertura = datetime.now(UTC)
        cierre = apertura + timedelta(days=7)
        actividad_id = await _crear_actividad(event_store, apertura, cierre)
        controller = _controller(event_store)

        actividad = await controller.modificar_titulo(
            actividad_id, "Parcial 1 (final)", docente_id=DOCENTE_DE_PRUEBA
        )

        assert actividad.titulo == "Parcial 1 (final)"
