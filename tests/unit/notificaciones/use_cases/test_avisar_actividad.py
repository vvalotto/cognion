"""`US-RT-06`: un solo caso de uso para los tres avisos, protegido y con buena redacción."""

from __future__ import annotations

import logging
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from src.notificaciones.entities.aviso_de_actividad import AvisoDeActividad, TipoDeAviso
from src.notificaciones.use_cases.avisar_actividad import AvisarActividadUseCase
from tests.unit.notificaciones._dobles import (
    FakeCanalEnvioPort,
    FakeComisionConsultaPort,
    destinatario,
)

pytestmark = pytest.mark.historia("US-RT-06")

AHORA = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)
TIPOS = [TipoDeAviso.APERTURA, TipoDeAviso.CIERRE, TipoDeAviso.ELIMINACION]


def _aviso(tipo, materia_id, comisiones=None, apertura=None, cierre=None, titulo="Parcial 1"):
    return AvisoDeActividad(
        tipo=tipo,
        actividad_id=uuid4(),
        materia_id=materia_id,
        materia_nombre="Ingeniería de Software",
        titulo=titulo,
        comisiones_ids=comisiones or [],
        fecha_apertura=apertura or AHORA - timedelta(hours=1),
        fecha_cierre=cierre or AHORA + timedelta(days=1),
    )


def _caso(consulta=None, canal=None):
    consulta = consulta or FakeComisionConsultaPort()
    canal = canal or FakeCanalEnvioPort()
    return AvisarActividadUseCase(consulta, canal, reloj=lambda: AHORA), consulta, canal


def _con_roster(materia_id, comision_id, *emails):
    consulta = FakeComisionConsultaPort()
    consulta.comisiones_por_materia[materia_id] = [comision_id]
    consulta.destinatarios_por_comisiones[(comision_id,)] = [
        destinatario(email.split("@")[0], email) for email in emails
    ]
    return consulta


@pytest.mark.parametrize("tipo", TIPOS)
async def test_sin_comisiones_indicadas_resuelve_las_de_la_materia_igual_en_los_tres(tipo):
    materia_id, comision_id = uuid4(), uuid4()
    caso, _, canal = _caso(_con_roster(materia_id, comision_id, "ana@x.com", "bruno@x.com"))

    await caso.execute(_aviso(tipo, materia_id))

    assert [e for e, _, _ in canal.enviados] == ["ana@x.com", "bruno@x.com"]
    assert canal.materias == [materia_id, materia_id]


@pytest.mark.parametrize("tipo", TIPOS)
async def test_con_comisiones_indicadas_no_consulta_las_de_la_materia(tipo):
    materia_id, comision_id = uuid4(), uuid4()
    consulta = _con_roster(materia_id, comision_id, "ana@x.com")
    consulta.falla_comisiones = True  # si las pidiera, el aviso no enviaría nada
    caso, _, canal = _caso(consulta)

    await caso.execute(_aviso(tipo, materia_id, [comision_id]))

    assert [e for e, _, _ in canal.enviados] == ["ana@x.com"]


@pytest.mark.parametrize("tipo", TIPOS)
async def test_materia_sin_comisiones_no_envia_ni_consulta_destinatarios(tipo):
    caso, consulta, canal = _caso()

    await caso.execute(_aviso(tipo, uuid4()))

    assert canal.enviados == [] and consulta.consultas_de_destinatarios == 0


async def test_reproduccion_not_di_01_falla_la_consulta_de_destinatarios_no_propaga(caplog):
    materia_id, comision_id = uuid4(), uuid4()
    consulta = _con_roster(materia_id, comision_id, "ana@x.com")
    consulta.falla_destinatarios = True
    caso, _, canal = _caso(consulta)

    with caplog.at_level(logging.WARNING):
        await caso.execute(_aviso(TipoDeAviso.CIERRE, materia_id))

    assert canal.enviados == []
    assert "Fallo al resolver los destinatarios" in caplog.text


async def test_falla_la_consulta_de_comisiones_de_la_materia_no_propaga(caplog):
    consulta = FakeComisionConsultaPort()
    consulta.falla_comisiones = True
    caso, _, canal = _caso(consulta)

    with caplog.at_level(logging.WARNING):
        await caso.execute(_aviso(TipoDeAviso.ELIMINACION, uuid4()))

    assert canal.enviados == []
    assert "Fallo al resolver los destinatarios" in caplog.text


async def test_un_envio_que_falla_no_corta_a_los_demas(caplog):
    materia_id, comision_id = uuid4(), uuid4()
    caso, _, canal = _caso(_con_roster(materia_id, comision_id, "ana@x.com", "bruno@x.com"))
    canal.falla_para.add("ana@x.com")

    with caplog.at_level(logging.WARNING):
        await caso.execute(_aviso(TipoDeAviso.APERTURA, materia_id))

    assert [e for e, _, _ in canal.enviados] == ["bruno@x.com"]
    assert "Fallo al enviar el aviso" in caplog.text


async def test_nunca_propaga_aunque_fallen_todos_los_envios():
    materia_id, comision_id = uuid4(), uuid4()
    caso, _, canal = _caso(_con_roster(materia_id, comision_id, "ana@x.com"))
    canal.falla_para.add("ana@x.com")

    await caso.execute(_aviso(TipoDeAviso.CIERRE, materia_id))


async def test_el_correo_lleva_fechas_en_hora_de_argentina_y_no_el_id_de_la_actividad():
    materia_id, comision_id = uuid4(), uuid4()
    caso, _, canal = _caso(_con_roster(materia_id, comision_id, "ana@x.com"))
    aviso = _aviso(
        TipoDeAviso.APERTURA,
        materia_id,
        apertura=datetime(2026, 12, 10, 11, 0, tzinfo=UTC),
        cierre=datetime(2026, 12, 11, 20, 0, tzinfo=UTC),
    )

    await caso.execute(aviso)

    _, asunto, cuerpo = canal.enviados[0]
    assert asunto == "Nueva actividad disponible: Parcial 1"
    assert "Se abrió una nueva actividad" in cuerpo
    assert "Apertura: 10/12/2026 08:00" in cuerpo
    assert "Cierre: 11/12/2026 17:00" in cuerpo
    assert "T" not in cuerpo.split("Apertura:")[1].split("\n")[0]
    assert str(aviso.actividad_id) not in cuerpo


async def test_apertura_futura_se_redacta_como_programada():
    materia_id, comision_id = uuid4(), uuid4()
    caso, _, canal = _caso(_con_roster(materia_id, comision_id, "ana@x.com"))
    aviso = _aviso(
        TipoDeAviso.APERTURA,
        materia_id,
        apertura=datetime(2026, 12, 15, 17, 0, tzinfo=UTC),
        cierre=datetime(2026, 12, 16, 17, 0, tzinfo=UTC),
    )

    await caso.execute(aviso)

    _, asunto, cuerpo = canal.enviados[0]
    assert asunto == "Nueva actividad programada: Parcial 1"
    assert "Todavía no se puede rendir: abre el 15/12/2026 14:00." in cuerpo
    assert "Se abrió" not in cuerpo
    assert "Cierre: 16/12/2026 14:00" in cuerpo


@pytest.mark.parametrize(
    ("tipo", "asunto", "frase"),
    [
        (TipoDeAviso.CIERRE, "Actividad cerrada: Parcial 1", "Se cerró la siguiente actividad"),
        (
            TipoDeAviso.ELIMINACION,
            "Actividad eliminada: Parcial 1",
            "Se eliminó la siguiente actividad",
        ),
    ],
)
async def test_cierre_y_eliminacion_conservan_su_texto(tipo, asunto, frase):
    materia_id, comision_id = uuid4(), uuid4()
    caso, _, canal = _caso(_con_roster(materia_id, comision_id, "ana@x.com"))

    await caso.execute(_aviso(tipo, materia_id))

    _, asunto_enviado, cuerpo = canal.enviados[0]
    assert asunto_enviado == asunto
    assert frase in cuerpo and "Ingeniería de Software" in cuerpo
