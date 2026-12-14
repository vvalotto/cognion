"""`EliminarSesionEnVivoUseCase`: persistencia, aviso a la sala, rechazos y reintento."""

from uuid import uuid4

import pytest

from src.actividad_evaluativa.entities.errors import (
    ComisionNoAutorizada,
    ConcurrenciaOptimistaError,
    SesionNoExiste,
    SesionYaIniciada,
)
from src.actividad_evaluativa.entities.ports.event_store_port import EventoParaAlmacenar
from src.actividad_evaluativa.use_cases.crear_sesion_en_vivo import CrearSesionEnVivoUseCase
from src.actividad_evaluativa.use_cases.eliminar_sesion_en_vivo import (
    EliminarSesionEnVivoUseCase,
)
from src.actividad_evaluativa.use_cases.sesiones_en_vivo import (
    AGGREGATE_TYPE_SESION,
    SesionesEnVivo,
)
from tests._eventos import completo
from tests._reloj import RelojDePrueba
from tests.unit.inc3._fakes import (
    DOCENTE_DE_PRUEBA,
    FakeEventStore,
    FakePreguntaConsultaPort,
    MateriaSiempreActiva,
)
from tests.unit.inc6._fakes import FakeCanalTiempoReal, FakeComisionConsultaPort

pytestmark = pytest.mark.historia("US-MF-02")


async def _escenario(event_store: FakeEventStore | None = None):
    comision_id, materia_id = uuid4(), uuid4()
    comision_consulta = FakeComisionConsultaPort()
    comision_consulta.materias[comision_id] = materia_id
    preguntas = FakePreguntaConsultaPort()
    preguntas.ids_activas[materia_id] = [uuid4() for _ in range(3)]
    event_store = event_store or FakeEventStore()
    sesiones = SesionesEnVivo(event_store)
    sesion = await CrearSesionEnVivoUseCase(
        comision_consulta, preguntas, MateriaSiempreActiva(), sesiones, RelojDePrueba()
    ).execute(comision_id, 3, 30, docente_id=DOCENTE_DE_PRUEBA)
    canal = FakeCanalTiempoReal()
    use_case = EliminarSesionEnVivoUseCase(sesiones, canal, comision_consulta, RelojDePrueba())
    return use_case, event_store, canal, sesion


async def _tipos(event_store, sesion_id) -> list[str]:
    return [e.event_type for e in await event_store.load(AGGREGATE_TYPE_SESION, sesion_id)]


async def _sembrar(event_store, sesion_id, tipo: str) -> None:
    secuencia = len(await event_store.load(AGGREGATE_TYPE_SESION, sesion_id))
    await FakeEventStore.append(
        event_store,
        AGGREGATE_TYPE_SESION,
        sesion_id,
        secuencia,
        [EventoParaAlmacenar(event_type=tipo, payload=completo({"sesion_id": str(sesion_id)}))],
    )


async def test_agrega_el_evento_y_avisa_a_la_sala():
    use_case, event_store, canal, sesion = await _escenario()

    await use_case.execute(sesion.id, docente_id=DOCENTE_DE_PRUEBA)

    assert (await _tipos(event_store, sesion.id))[-1] == "SesionEnVivoEliminada"
    assert canal.publicados == [(sesion.id, {"tipo": "sesion_cancelada"})]


async def test_una_cancelada_se_elimina():
    use_case, event_store, _, sesion = await _escenario()
    await _sembrar(event_store, sesion.id, "SesionEnVivoCancelada")

    await use_case.execute(sesion.id, docente_id=DOCENTE_DE_PRUEBA)

    assert (await _tipos(event_store, sesion.id))[-1] == "SesionEnVivoEliminada"


async def test_una_iniciada_no_se_elimina_ni_avisa():
    use_case, event_store, canal, sesion = await _escenario()
    await _sembrar(event_store, sesion.id, "SesionEnVivoIniciada")

    with pytest.raises(SesionYaIniciada):
        await use_case.execute(sesion.id, docente_id=DOCENTE_DE_PRUEBA)

    assert canal.publicados == []


async def test_inexistente_y_ya_eliminada():
    use_case, _, _, sesion = await _escenario()
    await use_case.execute(sesion.id, docente_id=DOCENTE_DE_PRUEBA)

    for sesion_id in (uuid4(), sesion.id):
        with pytest.raises(SesionNoExiste):
            await use_case.execute(sesion_id, docente_id=DOCENTE_DE_PRUEBA)


async def test_un_docente_de_otra_comision_no_elimina():
    use_case, event_store, canal, sesion = await _escenario()

    with pytest.raises(ComisionNoAutorizada):
        await use_case.execute(sesion.id, docente_id=uuid4())

    assert len(await _tipos(event_store, sesion.id)) == 1
    assert canal.publicados == []


class _PierdeLaCarrera(FakeEventStore):
    """Antes del primer intento de eliminar, otro comando escribe `evento_ganador`."""

    evento_ganador: str | None = None

    async def append(self, aggregate_type, aggregate_id, expected_sequence_number, events):
        if self.evento_ganador and events[0].event_type == "SesionEnVivoEliminada":
            ganador, self.evento_ganador = self.evento_ganador, None
            await _sembrar(self, aggregate_id, ganador)
            raise ConcurrenciaOptimistaError(aggregate_type, aggregate_id, 1, 2)
        await super().append(aggregate_type, aggregate_id, expected_sequence_number, events)


async def test_si_otro_cancela_primero_reintenta_y_elimina():
    event_store = _PierdeLaCarrera()
    use_case, _, _, sesion = await _escenario(event_store)
    event_store.evento_ganador = "SesionEnVivoCancelada"

    await use_case.execute(sesion.id, docente_id=DOCENTE_DE_PRUEBA)

    assert (await _tipos(event_store, sesion.id))[-1] == "SesionEnVivoEliminada"


async def test_si_otro_inicia_primero_se_rechaza():
    event_store = _PierdeLaCarrera()
    use_case, _, canal, sesion = await _escenario(event_store)
    event_store.evento_ganador = "SesionEnVivoIniciada"

    with pytest.raises(SesionYaIniciada):
        await use_case.execute(sesion.id, docente_id=DOCENTE_DE_PRUEBA)

    assert canal.publicados == []
