"""Steps BDD de `US-MF-02`: eliminar actividades y sesiones que nadie inició."""

from __future__ import annotations

import asyncio

import pytest
from fastapi.testclient import TestClient
from pytest_bdd import given, parsers, scenarios, then, when

from src.app import app
from src.notificaciones.frameworks.adapters.smtp_canal_envio import SmtpCanalEnvio
from tests.integration.inc6._helpers import (
    cerrar_pregunta_actual,
    finalizar_sesion,
    iniciar_sesion,
    mostrar_opciones,
    unirse_a_sesion,
)
from tests.step_defs.actividad_evaluativa._eliminacion_api import (
    crear_actividad,
    docente_ajeno,
    eliminar_actividad,
    eliminar_sesion,
    ids_para_el_docente,
    ids_para_el_estudiante,
    limpiar,
    pedir,
    preparar_aula,
    sesiones_de_la_comision,
)

pytestmark = pytest.mark.historia("US-MF-02")

scenarios("../../features/actividad_evaluativa/US-MF-02-eliminar-actividades-no-iniciadas.feature")


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture(autouse=True)
def base_limpia():
    run(limpiar())
    yield
    run(limpiar())


@pytest.fixture
def context():
    return {}


@pytest.fixture
def correos(monkeypatch) -> list[tuple[str, str]]:
    """`(destinatario, asunto)` de cada correo que la aplicación intenta enviar."""
    enviados: list[tuple[str, str]] = []

    async def enviar(self, destinatario_email, asunto, cuerpo, materia_id=None):
        enviados.append((destinatario_email, asunto))

    monkeypatch.setattr(SmtpCanalEnvio, "enviar", enviar)
    return enviados


@given("un docente asignado a una comisión de la materia, con estudiantes")
def aula(context, correos):
    context["aula"] = run(preparar_aula())


# --- Período abierto ---


@given(
    parsers.re(
        r"una actividad de período abierto (?P<estado>programada|en curso|cerrada|vencida) sin evaluaciones"
    )
)
def actividad_sin_evaluaciones(context, correos, estado):
    context["actividad_id"] = run(crear_actividad(context["aula"], estado))
    correos.clear()


@given("una actividad de período abierto en curso con una evaluación")
def actividad_con_evaluacion(context):
    context["actividad_id"] = run(crear_actividad(context["aula"]))
    iniciada = run(
        pedir(
            "POST",
            "/evaluaciones",
            context["aula"].estudiante,
            json={"actividad_id": context["actividad_id"]},
        )
    )
    assert iniciada.status_code == 200, iniciada.text


@given("una actividad de período abierto en curso eliminada")
def actividad_eliminada(context):
    context["actividad_id"] = run(crear_actividad(context["aula"]))
    assert (
        run(eliminar_actividad(context["actividad_id"], context["aula"].docente)).status_code == 204
    )


@when("el docente la elimina")
def la_elimina(context):
    context["response"] = run(eliminar_actividad(context["actividad_id"], context["aula"].docente))
    assert context["response"].status_code == 204, context["response"].text


@when("el docente intenta eliminarla")
def intenta_eliminarla(context):
    context["response"] = run(
        eliminar_actividad(context["actividad_id"], context["aula"].docente, avisar=True)
    )


@when("el docente la elimina con aviso a los estudiantes")
def la_elimina_con_aviso(context):
    context["response"] = run(
        eliminar_actividad(context["actividad_id"], context["aula"].docente, avisar=True)
    )


@when(parsers.parse("se intenta {operacion}"), target_fixture="rechazo")
def se_intenta(context, operacion):
    aula, actividad = context["aula"], context["actividad_id"]
    pedidos = {
        "iniciar la evaluación": (
            "POST",
            "/evaluaciones",
            aula.estudiante,
            {"actividad_id": actividad},
        ),
        "extender el plazo": (
            "PATCH",
            f"/actividades/{actividad}/periodo",
            aula.docente,
            {"nueva_fecha_cierre": "2099-01-01T00:00:00Z"},
        ),
        "editar el título": (
            "PATCH",
            f"/actividades/{actividad}/titulo",
            aula.docente,
            {"nuevo_titulo": "Otro"},
        ),
        "cerrarla": ("POST", f"/actividades/{actividad}/cerrar", aula.docente, None),
        "volver a eliminarla": (
            "POST",
            f"/actividades/{actividad}/eliminar",
            aula.docente,
            {"avisar_estudiantes": False},
        ),
    }
    metodo, ruta, headers, cuerpo = pedidos[operacion]
    return run(pedir(metodo, ruta, headers, json=cuerpo))


@then("no figura en las actividades del docente ni en las del estudiante")
def no_figura(context):
    assert context["actividad_id"] not in run(ids_para_el_docente(context["aula"]))
    assert context["actividad_id"] not in run(ids_para_el_estudiante(context["aula"]))


@then("consultarla responde que no existe")
def consultarla_no_existe(context):
    respuesta = run(
        pedir("GET", f"/actividades/{context['actividad_id']}", context["aula"].docente)
    )
    assert respuesta.status_code == 404, respuesta.text


@then("la eliminación se rechaza con 422")
def rechazo_422(context):
    assert context["response"].status_code == 422, context["response"].text


@then("la actividad sigue figurando")
def sigue_figurando(context, correos):
    assert context["actividad_id"] in run(ids_para_el_docente(context["aula"]))
    assert "Actividad eliminada: Parcial 1" not in [asunto for _, asunto in correos]


@then("se rechaza porque la actividad no existe")
def no_existe_la_actividad(rechazo):
    assert rechazo.status_code == 404, rechazo.text


@then('cada destinatario del correo de apertura recibe "Actividad eliminada"')
def reciben_el_aviso(context, correos):
    assert len(correos) == len(context["aula"].estudiantes)
    assert {asunto for _, asunto in correos} == {"Actividad eliminada: Parcial 1"}


@then("la actividad se elimina")
def se_elimina(context):
    assert context["response"].status_code == 204, context["response"].text
    assert context["actividad_id"] not in run(ids_para_el_docente(context["aula"]))


@then("no se envía ningún correo")
def sin_correos(correos):
    assert correos == []


# --- Sesiones en vivo ---


async def _avanzar(sesion_id: str, estado: str) -> None:
    await iniciar_sesion(sesion_id)
    if estado == "finalizada":
        await mostrar_opciones(sesion_id)
        await cerrar_pregunta_actual(sesion_id)
        await finalizar_sesion(sesion_id)


async def _estado(aula) -> str:
    respuesta = await pedir("GET", f"/sesiones-en-vivo/{aula.sesion_id}", aula.docente)
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()["estado"]


@given("una sesión en vivo en espera con estudiantes unidos")
def sesion_con_unidos(context):
    for _, headers in context["aula"].estudiantes:
        run(unirse_a_sesion(context["aula"].sesion_id, headers))


@given("una sesión en vivo cancelada")
def sesion_cancelada(context):
    aula = context["aula"]
    cancelada = run(pedir("POST", f"/sesiones-en-vivo/{aula.sesion_id}/cancelar", aula.docente))
    assert cancelada.status_code == 200, cancelada.text


@given("una sesión en vivo en curso")
def sesion_en_curso(context):
    run(_avanzar(context["aula"].sesion_id, "en curso"))


@given("una sesión en vivo finalizada")
def sesion_finalizada(context):
    run(_avanzar(context["aula"].sesion_id, "finalizada"))


@given("una sesión en vivo eliminada")
def sesion_eliminada(context):
    aula = context["aula"]
    assert run(eliminar_sesion(aula.sesion_id, aula.docente)).status_code == 204


@when("el docente elimina la sesión")
def elimina_la_sesion(context):
    aula = context["aula"]
    tokens = [headers["Authorization"].split()[1] for _, headers in aula.estudiantes]
    with TestClient(app) as client:
        sockets = [
            client.websocket_connect(f"/sesiones-en-vivo/{aula.sesion_id}/canal?token={token}")
            for token in tokens
        ]
        conectados = [ws.__enter__() for ws in sockets]
        try:
            respuesta = client.post(
                f"/sesiones-en-vivo/{aula.sesion_id}/eliminar", headers=aula.docente
            )
            assert respuesta.status_code == 204, respuesta.text
            context["mensajes"] = [ws.receive_json() for ws in conectados]
        finally:
            for ws in sockets:
                ws.__exit__(None, None, None)


@when("el docente intenta eliminar la sesión")
def intenta_eliminar_la_sesion(context):
    aula = context["aula"]
    context["estado_previo"] = run(_estado(aula))
    context["response"] = run(eliminar_sesion(aula.sesion_id, aula.docente))


@when(parsers.parse("se intenta {operacion} la sesión"), target_fixture="rechazo")
def se_intenta_sobre_la_sesion(context, operacion):
    aula = context["aula"]
    base = f"/sesiones-en-vivo/{aula.sesion_id}"
    pedidos = {
        "unirse a": ("POST", f"{base}/unirse", aula.estudiante),
        "consultar": ("GET", base, aula.docente),
        "iniciar": ("POST", f"{base}/iniciar", aula.docente),
        "cancelar": ("POST", f"{base}/cancelar", aula.docente),
        "eliminar": ("POST", f"{base}/eliminar", aula.docente),
    }
    return run(pedir(*pedidos[operacion]))


@then("la sala recibe el aviso de sesión cancelada")
def la_sala_recibe(context):
    assert context["mensajes"] == [{"tipo": "sesion_cancelada"}] * 2


@then("la sesión no figura en la comisión")
def la_sesion_no_figura(context):
    assert context["aula"].sesion_id not in run(sesiones_de_la_comision(context["aula"]))


@then("la sesión sigue figurando en su estado")
def la_sesion_sigue(context):
    aula = context["aula"]
    assert run(_estado(aula)) == context["estado_previo"]


@then("se rechaza porque la sesión no existe")
def no_existe_la_sesion(rechazo):
    assert rechazo.status_code == 404, rechazo.text


# --- Autorización y estadísticas ---


@given("una actividad de período abierto sin uso")
def actividad_sin_uso(context):
    context["tipo"] = "actividad"
    context["actividad_id"] = run(crear_actividad(context["aula"]))


@given("una sesión en vivo sin uso")
def sesion_sin_uso(context):
    context["tipo"] = "sesion"


@given("un docente sin comisiones en la materia")
@given("un docente no asignado a esa comisión")
def otro_docente(context):
    context["otro"] = docente_ajeno()


@when("ese docente intenta eliminarla")
def el_otro_intenta(context):
    context["response"] = run(
        eliminar_actividad(context["actividad_id"], context["otro"])
        if context["tipo"] == "actividad"
        else eliminar_sesion(context["aula"].sesion_id, context["otro"])
    )


@then("la eliminación se rechaza con 403")
def rechazo_403(context):
    assert context["response"].status_code == 403, context["response"].text


@given("dos actividades de período abierto en curso sin evaluaciones")
def dos_actividades(context):
    context["actividad_id"] = run(crear_actividad(context["aula"]))
    run(crear_actividad(context["aula"], titulo="Parcial 2"))


async def _pendientes(aula) -> set[int]:
    respuesta = await pedir(
        "GET",
        f"/analytics/materias/{aula.materia_id}/comisiones/{aula.comision_id}/desempeno",
        aula.docente,
    )
    assert respuesta.status_code == 200, respuesta.text
    return {fila["actividades_pendientes"] for fila in respuesta.json()}


@when("el docente elimina una")
def elimina_una(context):
    assert run(_pendientes(context["aula"])) == {2}
    assert (
        run(eliminar_actividad(context["actividad_id"], context["aula"].docente)).status_code == 204
    )


@then("la completitud de la comisión solo considera la otra")
def solo_la_otra(context):
    assert run(_pendientes(context["aula"])) == {1}
