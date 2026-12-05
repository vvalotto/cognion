"""`NotificarEliminacionUseCase`: destinatarios, mensaje y tolerancia a fallos de envío."""

from uuid import uuid4

import pytest

from src.notificaciones.use_cases.notificar_eliminacion import NotificarEliminacionUseCase
from tests.unit.inc5.test_notificar_cierre_use_case import (
    FakeCanalEnvioPort,
    FakeComisionConsultaPort,
    _destinatario,
)

pytestmark = pytest.mark.historia("US-MF-02")


def _escenario():
    materia_id, comision_id = uuid4(), uuid4()
    consulta = FakeComisionConsultaPort()
    consulta.comisiones_por_materia[materia_id] = [comision_id]
    consulta.destinatarios_por_comisiones[(comision_id,)] = [
        _destinatario("Ana", "ana@example.com"),
        _destinatario("Bruno", "bruno@example.com"),
    ]
    canal = FakeCanalEnvioPort()
    return NotificarEliminacionUseCase(consulta, canal), canal, materia_id, comision_id


@pytest.mark.parametrize("restringida", [True, False])
async def test_avisa_a_los_destinatarios_de_la_apertura(restringida):
    use_case, canal, materia_id, comision_id = _escenario()

    await use_case.execute(
        uuid4(), materia_id, "Ingeniería", "Parcial", [comision_id] if restringida else []
    )

    assert [email for email, _, _ in canal.enviados] == ["ana@example.com", "bruno@example.com"]
    _, asunto, cuerpo = canal.enviados[0]
    assert asunto == "Actividad eliminada: Parcial"
    assert "Ingeniería" in cuerpo
    assert canal.materias == [materia_id, materia_id]


async def test_un_envio_que_falla_no_corta_los_demas():
    use_case, canal, materia_id, _ = _escenario()
    canal.falla_para = {"ana@example.com"}

    await use_case.execute(uuid4(), materia_id, "Ingeniería", "Parcial", [])

    assert [email for email, _, _ in canal.enviados] == ["bruno@example.com"]


async def test_materia_sin_comisiones_no_envia():
    use_case, canal, _, _ = _escenario()

    await use_case.execute(uuid4(), uuid4(), "Ingeniería", "Parcial", [])

    assert canal.enviados == []
