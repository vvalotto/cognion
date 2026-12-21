"""Steps BDD de `US-RT-06`: avisos de actividad (escenarios `@backend`)."""

from __future__ import annotations

import asyncio
import logging
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest
from pytest_bdd import given, scenarios, then, when

from src.notificaciones import publico
from src.notificaciones.entities.aviso_de_actividad import AvisoDeActividad, TipoDeAviso
from src.notificaciones.use_cases.avisar_actividad import AvisarActividadUseCase
from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.conftest import _limpiar_tablas_identidad
from tests.integration.notificaciones.frameworks.test_avisos_con_cuentas_deshabilitadas_integration import (
    _Canal,
    _comision_con_dos_estudiantes,
)
from tests.unit.notificaciones._dobles import (
    FakeCanalEnvioPort,
    FakeComisionConsultaPort,
    destinatario,
)

pytestmark = pytest.mark.historia("US-RT-06")

scenarios("../../features/notificaciones/US-RT-06-avisos-de-actividad.feature")

AHORA = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)
TIPOS = {
    "apertura": TipoDeAviso.APERTURA,
    "cierre": TipoDeAviso.CIERRE,
    "eliminación": TipoDeAviso.ELIMINACION,
}


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture(autouse=True)
def base_limpia():
    """El escenario de la cuenta deshabilitada deja comisión y estudiantes: no se heredan."""
    run(_limpiar_tablas_identidad())
    yield
    run(_limpiar_tablas_identidad())


@pytest.fixture
def ctx():
    consulta, canal = FakeComisionConsultaPort(), FakeCanalEnvioPort()
    return {
        "consulta": consulta,
        "canal": canal,
        "caso": AvisarActividadUseCase(consulta, canal, reloj=lambda: AHORA),
        "materia_id": uuid4(),
        "apertura": AHORA - timedelta(hours=1),
        "cierre": AHORA + timedelta(days=1),
    }


def _aviso(ctx, tipo):
    return AvisoDeActividad(
        tipo,
        uuid4(),
        ctx["materia_id"],
        "Ingeniería",
        "Parcial",
        [],
        ctx["apertura"],
        ctx["cierre"],
    )


def _con_roster(ctx, *emails):
    comision_id = uuid4()
    ctx["consulta"].comisiones_por_materia[ctx["materia_id"]] = [comision_id]
    ctx["consulta"].destinatarios_por_comisiones[(comision_id,)] = [
        destinatario(email.split("@")[0], email) for email in emails
    ]


# --- A. Destinatarios ---


@given("una comisión con dos estudiantes, uno con la cuenta deshabilitada")
def _comision_con_deshabilitada(ctx):
    async def preparar():
        async with unidad_de_trabajo() as session:
            return await _comision_con_dos_estudiantes(session)

    ctx["comision"], ctx["ana"], _ = run(preparar())


@when("se avisa la apertura de una actividad de esa comisión")
def _avisar_apertura_real(ctx, monkeypatch):
    canal = _Canal()
    canal.enviados = []
    monkeypatch.setattr(publico, "SmtpCanalEnvio", lambda **_: canal)
    ctx["canal_real"] = canal
    comision = ctx["comision"]

    async def avisar():
        async with unidad_de_trabajo() as session:
            await publico.AvisosDeNotificaciones(session).avisar_apertura(
                uuid4(),
                comision.materia_id,
                "Ingeniería",
                "Parcial",
                datetime.now(UTC) - timedelta(hours=1),
                datetime.now(UTC) + timedelta(days=1),
                [comision.id],
            )

    run(avisar())


@then("el correo llega solo al estudiante habilitado")
def _solo_habilitado(ctx):
    assert [e for e, _, _ in ctx["canal_real"].enviados] == [ctx["ana"].email]


@given("una materia con una comisión y sin comisiones indicadas")
def _materia_con_comision(ctx):
    _con_roster(ctx, "ana@x.com", "bruno@x.com")


@when("se avisa apertura, cierre y eliminación")
def _avisar_los_tres(ctx):
    for tipo in TIPOS.values():
        run(ctx["caso"].execute(_aviso(ctx, tipo)))


@then("los tres llegan a los estudiantes de esa comisión")
def _tres_llegan(ctx):
    emails = [e for e, _, _ in ctx["canal"].enviados]
    assert emails == ["ana@x.com", "bruno@x.com"] * 3


@given("una materia sin comisiones y sin comisiones indicadas")
def _materia_sin_comisiones(ctx):
    pass


@when("se avisa cualquiera de los tres")
def _avisar_cualquiera(ctx):
    for tipo in TIPOS.values():
        run(ctx["caso"].execute(_aviso(ctx, tipo)))


@then("no se envía nada")
def _nada(ctx):
    assert ctx["canal"].enviados == []


# --- B. Fallas ---


@given("una consulta de destinatarios que lanza un error")
def _falla_destinatarios(ctx):
    _con_roster(ctx, "ana@x.com")
    ctx["consulta"].falla_destinatarios = True


@given("una consulta de comisiones que lanza un error")
def _falla_comisiones(ctx):
    ctx["consulta"].falla_comisiones = True


@when("se avisa el cierre de una actividad")
def _avisar_cierre(ctx, caplog):
    with caplog.at_level(logging.WARNING):
        run(ctx["caso"].execute(_aviso(ctx, TipoDeAviso.CIERRE)))


@when("se avisa la eliminación de una actividad")
def _avisar_eliminacion(ctx, caplog):
    with caplog.at_level(logging.WARNING):
        run(ctx["caso"].execute(_aviso(ctx, TipoDeAviso.ELIMINACION)))


@then("el aviso no lanza y deja un warning en el log")
def _no_lanza(ctx, caplog):
    assert ctx["canal"].enviados == []
    assert any(r.levelno == logging.WARNING for r in caplog.records)


@given("dos destinatarios y un envío que falla para el primero")
def _envio_falla(ctx):
    _con_roster(ctx, "ana@x.com", "bruno@x.com")
    ctx["canal"].falla_para.add("ana@x.com")


@when("se avisa la apertura")
def _avisar_apertura(ctx):
    run(ctx["caso"].execute(_aviso(ctx, TipoDeAviso.APERTURA)))


@then("el segundo recibe el correo")
def _segundo_recibe(ctx):
    assert [e for e, _, _ in ctx["canal"].enviados] == ["bruno@x.com"]


# --- C. Redacción ---


@given("una actividad que abre a las 17:00 UTC y cierra a las 20:00 UTC")
def _fechas_utc(ctx):
    _con_roster(ctx, "ana@x.com")
    ctx["apertura"] = datetime(2026, 12, 10, 17, 0, tzinfo=UTC)
    ctx["cierre"] = datetime(2026, 12, 10, 20, 0, tzinfo=UTC)
    ctx["caso"] = AvisarActividadUseCase(
        ctx["consulta"], ctx["canal"], reloj=lambda: datetime(2026, 12, 10, 18, 0, tzinfo=UTC)
    )


@then("el correo dice apertura 14:00 y cierre 17:00 en el formato dd/mm/aaaa hh:mm")
def _hora_argentina(ctx):
    cuerpo = ctx["canal"].enviados[0][2]
    assert "Apertura: 10/12/2026 14:00" in cuerpo
    assert "Cierre: 10/12/2026 17:00" in cuerpo


@given("una actividad cuya apertura es futura")
def _apertura_futura(ctx):
    _con_roster(ctx, "ana@x.com")
    ctx["apertura"] = AHORA + timedelta(days=3)
    ctx["cierre"] = AHORA + timedelta(days=4)


@then("el asunto dice programada y el texto dice cuándo abre y que todavía no se puede rendir")
def _programada(ctx):
    _, asunto, cuerpo = ctx["canal"].enviados[0]
    assert "programada" in asunto
    assert "Todavía no se puede rendir: abre el 13/12/2026 09:00." in cuerpo


@given("una actividad cuya apertura ya pasó")
def _apertura_pasada(ctx):
    _con_roster(ctx, "ana@x.com")


@then("el asunto dice disponible y el texto dice Se abrió")
def _disponible(ctx):
    _, asunto, cuerpo = ctx["canal"].enviados[0]
    assert "disponible" in asunto and "Se abrió" in cuerpo
