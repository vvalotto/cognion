"""Una comisión cerrada no admite sesiones en vivo ni uniones (`US-MF-04a`)."""

from uuid import uuid4

import pytest

from src.actividad_evaluativa.entities.errors import ComisionCerrada
from src.actividad_evaluativa.use_cases._comision_abierta import exigir_comision_abierta
from src.actividad_evaluativa.use_cases.crear_sesion_en_vivo import CrearSesionEnVivoUseCase
from src.actividad_evaluativa.use_cases.sesiones_en_vivo import SesionesEnVivo
from src.actividad_evaluativa.use_cases.unirse_a_sesion_en_vivo import UnirseASesionEnVivoUseCase
from src.actividad_evaluativa.use_cases.verificar_autorizacion_comision import (
    VerificarAutorizacionComisionService,
)
from tests._reloj import RelojDePrueba
from tests.unit.inc3._fakes import (
    DOCENTE_DE_PRUEBA,
    FakeComisionConsultaPort,
    FakeEstudianteConsultaPort,
    FakeEventStore,
    FakePreguntaConsultaPort,
    MateriaSiempreActiva,
)
from tests.unit.inc6._fakes import (
    FakeCanalTiempoReal,
    FakeParticipantesSesionQueryPort,
    FakeProyeccionesEnVivo,
)


def _comisiones(*, cerrada: bool) -> tuple[FakeComisionConsultaPort, object, object]:
    comision_id, materia_id = uuid4(), uuid4()
    consulta = FakeComisionConsultaPort()
    consulta.materias[comision_id] = materia_id
    if cerrada:
        consulta.cerradas.add(comision_id)
    return consulta, comision_id, materia_id


async def test_exigir_comision_abierta_deja_pasar_una_abierta():
    consulta, comision_id, _ = _comisiones(cerrada=False)

    await exigir_comision_abierta(consulta, comision_id)


async def test_exigir_comision_abierta_rechaza_una_cerrada():
    consulta, comision_id, _ = _comisiones(cerrada=True)

    with pytest.raises(ComisionCerrada) as error:
        await exigir_comision_abierta(consulta, comision_id)

    assert error.value.codigo == "comision_cerrada"


async def test_el_servicio_de_autorizacion_verifica_que_este_abierta():
    consulta, comision_id, _ = _comisiones(cerrada=True)

    with pytest.raises(ComisionCerrada):
        await VerificarAutorizacionComisionService(consulta).verificar_abierta(comision_id)


async def test_no_se_crea_una_sesion_en_vivo_en_una_comision_cerrada():
    consulta, comision_id, materia_id = _comisiones(cerrada=True)
    preguntas = FakePreguntaConsultaPort()
    preguntas.ids_activas[materia_id] = [uuid4() for _ in range(10)]
    caso = CrearSesionEnVivoUseCase(
        consulta,
        preguntas,
        MateriaSiempreActiva(),
        SesionesEnVivo(FakeEventStore()),
        RelojDePrueba(),
    )

    with pytest.raises(ComisionCerrada):
        await caso.execute(comision_id, 5, 30, docente_id=DOCENTE_DE_PRUEBA)


async def test_un_estudiante_de_una_comision_cerrada_no_se_une():
    consulta, comision_id, materia_id = _comisiones(cerrada=False)
    preguntas = FakePreguntaConsultaPort()
    preguntas.ids_activas[materia_id] = [uuid4() for _ in range(10)]
    event_store = FakeEventStore()
    sesion = await CrearSesionEnVivoUseCase(
        consulta, preguntas, MateriaSiempreActiva(), SesionesEnVivo(event_store), RelojDePrueba()
    ).execute(comision_id, 5, 30, docente_id=DOCENTE_DE_PRUEBA)
    estudiantes = FakeEstudianteConsultaPort()
    estudiante_id = uuid4()
    estudiantes.estudiantes.add(estudiante_id)
    estudiantes.comisiones_por_estudiante[estudiante_id] = comision_id
    estudiantes.estudiantes_con_comision_cerrada.add(estudiante_id)
    caso = UnirseASesionEnVivoUseCase(
        estudiantes,
        event_store,
        FakeParticipantesSesionQueryPort(event_store),
        FakeCanalTiempoReal(),
        FakeProyeccionesEnVivo(),
        RelojDePrueba(),
    )

    with pytest.raises(ComisionCerrada):
        await caso.execute(sesion.id, estudiante_id)
