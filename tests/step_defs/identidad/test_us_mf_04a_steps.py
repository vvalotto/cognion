"""Steps BDD de `US-MF-04a`: el docente cierra y reabre una comisión (escenarios `@backend`)."""

from __future__ import annotations

import asyncio
import re
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from pytest_bdd import given, parsers, scenario, then, when
from sqlalchemy import text

from src.actividad_evaluativa.entities.eventos import ActividadEvaluativaCreada
from src.actividad_evaluativa.entities.eventos_registro import para_almacenar
from src.actividad_evaluativa.frameworks.event_store.sqlalchemy_event_store import (
    SQLAlchemyEventStore,
)
from src.notificaciones.frameworks.adapters.smtp_canal_envio import SmtpCanalEnvio
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.conftest import asignar_docente_a_comision_existente
from tests.integration.inc6._helpers import crear_estudiante, headers_de
from tests.step_defs.actividad_evaluativa._eliminacion_api import (
    Aula,
    crear_actividad,
    limpiar,
    pedir,
    preparar_aula,
)

pytestmark = pytest.mark.historia("US-MF-04a")

FEATURE = "../../features/identidad/US-MF-04a-cierre-de-comision.feature"

ESCENARIOS_DE_BACKEND = [
    "Cerrar una comisión",
    "No se cierra con trabajo en curso",
    "No se cierra con una sesión en vivo en espera",
    "Docente no asignado",
    "El administrador no cierra",
    "Reabrir una comisión",
    "Cerrar o reabrir dos veces",
    "Crear una actividad para una comisión cerrada",
    "Actividad de toda la materia",
    "Sesión en vivo en una comisión cerrada",
    "El estudiante conserva sus resultados",
    "Avisos",
    "Link de invitación grupal",
    "Comisión deshabilitada",
    "Invitación individual y autorregistro",
]

for _nombre in ESCENARIOS_DE_BACKEND:

    @scenario(FEATURE, _nombre)
    def _escenario():  # pragma: no cover - lo ejecuta pytest-bdd
        pass

    _escenario.__name__ = "test_" + re.sub(r"\W+", "_", _nombre.lower())
    globals()[_escenario.__name__] = _escenario
del _escenario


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


def _aula(context) -> Aula:
    return context["aula"]


async def _cancelar_la_sesion(aula: Aula) -> None:
    respuesta = await pedir("POST", f"/sesiones-en-vivo/{aula.sesion_id}/cancelar", aula.docente)
    assert respuesta.status_code == 200, respuesta.text


async def _cerrar(aula: Aula, headers: dict[str, str] | None = None):
    return await pedir("POST", f"/comisiones/{aula.comision_id}/cerrar", headers or aula.docente)


async def _reabrir(aula: Aula, headers: dict[str, str] | None = None):
    return await pedir("POST", f"/comisiones/{aula.comision_id}/reabrir", headers or aula.docente)


async def _leer(aula: Aula) -> dict:
    respuesta = await pedir("GET", f"/comisiones/{aula.comision_id}", aula.docente)
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


async def _cerrada(aula: Aula) -> None:
    await _cancelar_la_sesion(aula)
    respuesta = await _cerrar(aula)
    assert respuesta.status_code == 200, respuesta.text


async def _iniciar_evaluacion(aula: Aula, headers: dict[str, str], actividad_id: str):
    return await pedir("POST", "/evaluaciones", headers, json={"actividad_id": actividad_id})


# --- Contexto ---


@given("una comisión con un docente asignado y un estudiante inscripto")
def comision(context, correos):
    context["aula"] = run(preparar_aula())


@given("la comisión no tiene trabajo en curso")
def sin_trabajo(context):
    run(_cancelar_la_sesion(_aula(context)))


@given("la comisión está cerrada")
def comision_cerrada(context):
    run(_cerrada(_aula(context)))


@given("la comisión tiene una sesión en vivo en espera")
def sesion_en_espera(context):
    """`preparar_aula` ya deja una sesión en espera."""


@given("el estudiante tiene una evaluación suspendida")
def evaluacion_suspendida(context):
    aula = _aula(context)
    run(_cancelar_la_sesion(aula))
    actividad_id = run(crear_actividad(aula))
    evaluacion = run(_iniciar_evaluacion(aula, aula.estudiante, actividad_id)).json()
    suspendida = run(pedir("POST", f"/evaluaciones/{evaluacion['id']}/suspender", aula.estudiante))
    assert suspendida.status_code == 200, suspendida.text


@given("un docente que no está asignado a la comisión")
def docente_ajeno(context):
    context["quien"] = headers_de(uuid.uuid4(), TipoPerfil.DOCENTE)


@given("un administrador")
def administrador(context):
    context["quien"] = headers_de(uuid.uuid4(), TipoPerfil.ADMINISTRADOR)


@given("la comisión está cerrada y deshabilitada")
def cerrada_y_deshabilitada(context):
    aula = _aula(context)
    run(_cerrada(aula))
    admin = headers_de(uuid.uuid4(), TipoPerfil.ADMINISTRADOR)
    baja = run(pedir("DELETE", f"/comisiones/{aula.comision_id}", admin))
    assert baja.status_code in (200, 204), baja.text


async def _comision_abierta(aula: Aula, context) -> str:
    """Crea otra comisión, abierta, de la misma materia y un estudiante suyo."""
    admin = headers_de(uuid.uuid4(), TipoPerfil.ADMINISTRADOR)
    administrador_id = (await _leer(aula))["administrador_id"]
    otra = await pedir(
        "POST",
        "/comisiones",
        admin,
        json={
            "materia_id": aula.materia_id,
            "horario": "ma 14-16",
            "administrador_id": administrador_id,
        },
    )
    assert otra.status_code == 201, otra.text
    context["otra_comision"] = otra.json()["id"]
    context["otro_estudiante"] = (await crear_estudiante(context["otra_comision"]))[1]
    await asignar_docente_a_comision_existente(context["otra_comision"], aula.docente)
    return context["otra_comision"]


@given("la comisión está cerrada y hay otra comisión abierta de la misma materia")
def cerrada_y_otra_abierta(context):
    aula = _aula(context)
    run(_cancelar_la_sesion(aula))
    run(_comision_abierta(aula, context))
    assert run(_cerrar(aula)).status_code == 200


@given("el estudiante finalizó una evaluación y la comisión está cerrada")
def evaluacion_finalizada_y_cerrada(context):
    aula = _aula(context)
    actividad_id = run(crear_actividad(aula))
    evaluacion = run(_iniciar_evaluacion(aula, aula.estudiante, actividad_id)).json()
    finalizada = run(pedir("POST", f"/evaluaciones/{evaluacion['id']}/finalizar", aula.estudiante))
    assert finalizada.status_code == 200, finalizada.text
    context["evaluacion_id"] = evaluacion["id"]
    # `US-RT-03`: una comisión no cierra con actividades abiertas; esta se cierra antes.
    terminada = run(pedir("POST", f"/actividades/{actividad_id}/cerrar", aula.docente))
    assert terminada.status_code == 200, terminada.text
    run(_cerrada(aula))


# --- Acciones ---


@when("el docente asignado la cierra")
def cierra(context):
    context["response"] = run(_cerrar(_aula(context)))


@when("el docente asignado intenta cerrar la comisión")
def intenta_cerrar(context):
    context["response"] = run(_cerrar(_aula(context)))


@when("intenta cerrarla o reabrirla")
def intenta_cerrar_o_reabrir(context):
    aula = _aula(context)
    context["respuestas"] = [
        run(_cerrar(aula, context["quien"])),
        run(_reabrir(aula, context["quien"])),
    ]


@when("intenta cerrar la comisión")
def admin_intenta_cerrar(context):
    context["response"] = run(_cerrar(_aula(context), context["quien"]))


@when("el docente asignado la reabre")
def reabre(context):
    context["response"] = run(_reabrir(_aula(context)))


@when("se vuelve a cerrar")
def vuelve_a_cerrar(context):
    context["response"] = run(_cerrar(_aula(context)))


@when("el docente crea una actividad que la indica entre sus comisiones")
def crea_actividad_con_comision(context):
    aula = _aula(context)
    context["response"] = run(
        pedir(
            "POST",
            "/actividades",
            aula.docente,
            json={
                "materia_id": aula.materia_id,
                "fecha_apertura": "2026-01-01T00:00:00+00:00",
                "fecha_cierre": "2099-01-01T00:00:00+00:00",
                "cantidad_preguntas": 1,
                "cantidad_intentos_permitidos": 1,
                "titulo": "Parcial",
                "comisiones_ids": [aula.comision_id],
            },
        )
    )


@when("el docente crea una actividad sin comisiones indicadas")
def crea_actividad_sin_comisiones(context):
    """Desde `US-RT-02` toda actividad indica sus comisiones: la de «toda la materia» es la de las dos."""
    aula = _aula(context)
    context["actividad_id"] = run(_actividad_de_las_dos(aula, context["otra_comision"]))


async def _actividad_de_las_dos(aula: Aula, otra_comision: str) -> str:
    """Una actividad de la comisión cerrada y de la abierta, como si se hubiera creado antes del cierre."""
    return await _actividad_por_eventos(aula, {aula.comision_id, otra_comision})


async def _actividad_por_eventos(aula: Aula, comisiones: set[str]) -> str:
    """Escribe el evento de creación directo: la API ya no admite una comisión cerrada."""
    ahora = datetime.now(UTC)
    actividad_id = uuid.uuid4()
    creada = ActividadEvaluativaCreada(
        actividad_id=actividad_id,
        materia_id=uuid.UUID(aula.materia_id),
        fecha_apertura=ahora - timedelta(days=1),
        fecha_cierre=ahora + timedelta(days=1),
        cantidad_preguntas=1,
        cantidad_intentos_permitidos=1,
        titulo="Parcial 1",
        comisiones_ids=frozenset(uuid.UUID(c) for c in comisiones),
        ocurrido_en=ahora,
    )
    async with unidad_de_trabajo() as session:
        await SQLAlchemyEventStore(session).append(
            "ActividadEvaluativaPeriodoAbierto", actividad_id, 0, [para_almacenar(creada)]
        )
    return str(actividad_id)


@when("se crea una actividad de toda la materia")
def se_crea_actividad_de_la_materia(context, correos):
    """Se crea una actividad de la otra comisión de la materia (la cerrada ya no admite actividades)."""
    correos.clear()
    aula = _aula(context)
    otra = run(_comision_abierta(aula, context))
    context["actividad_id"] = run(crear_actividad(aula, comisiones=[otra]))


@when("el docente crea o inicia una sesión en vivo para ella, o un estudiante intenta unirse")
def sesion_en_comision_cerrada(context):
    aula = _aula(context)
    context["respuestas"] = [
        run(
            pedir(
                "POST",
                "/sesiones-en-vivo",
                aula.docente,
                json={
                    "comision_id": aula.comision_id,
                    "cantidad_preguntas": 1,
                    "tiempo_limite_por_pregunta_segundos": 30,
                },
            )
        ),
        run(pedir("POST", f"/sesiones-en-vivo/{aula.sesion_id}/unirse", aula.estudiante)),
    ]


@when("abre la revisión o descarga la constancia")
def revision_y_constancia(context):
    aula, evaluacion_id = _aula(context), context["evaluacion_id"]
    context["respuestas"] = [
        run(pedir("GET", f"/evaluaciones/{evaluacion_id}/revision", aula.estudiante)),
        run(pedir("GET", f"/evaluaciones/{evaluacion_id}/constancia", aula.estudiante)),
    ]


@when("el docente intenta generar un link de invitación grupal")
def intenta_link_grupal(context):
    aula = _aula(context)
    context["response"] = run(
        pedir(
            "POST",
            f"/comisiones/{aula.comision_id}/invitaciones-grupales",
            aula.docente,
            json={"duracion_minutos": 60},
        )
    )


@when("el docente genera una invitación individual, o un estudiante se autorregistra en ella")
def invitacion_o_autoregistro(context):
    aula = _aula(context)
    docente_id = run(_leer(aula))["docentes_asignados"][0]
    context["respuestas"] = [
        run(
            pedir(
                "POST",
                f"/comisiones/{aula.comision_id}/invitaciones",
                aula.docente,
                json={"docente_id": docente_id, "email_destinatario": "ana@fiuner.edu.ar"},
            )
        ),
        run(
            pedir(
                "POST",
                "/identidad/autoregistro/estudiante",
                {},
                json={
                    "nombre": "Ana",
                    "email": f"ana.{uuid.uuid4()}@fiuner.edu.ar",
                    "password": "Clave-segura-123",
                    "comision_id": aula.comision_id,
                },
            )
        ),
    ]


@when("un docente intenta reabrirla")
def docente_intenta_reabrir(context):
    context["response"] = run(_reabrir(_aula(context)))


# --- Resultados ---


@then("la comisión queda cerrada con el nombre del docente y la fecha")
def queda_cerrada(context):
    assert context["response"].status_code == 200, context["response"].text
    leida = run(_leer(_aula(context)))
    assert leida["cerrada"] is True
    assert leida["cerrada_en"] is not None
    assert leida["cerrada_por_nombre"]


@then("el estudiante no puede iniciar una evaluación ni unirse a una sesión en vivo")
def estudiante_bloqueado(context):
    aula = _aula(context)
    actividad_id = run(_actividad_por_eventos(aula, {aula.comision_id}))
    assert run(_iniciar_evaluacion(aula, aula.estudiante, actividad_id)).status_code == 422
    unirse = run(pedir("POST", f"/sesiones-en-vivo/{aula.sesion_id}/unirse", aula.estudiante))
    assert unirse.status_code == 422


@then(parsers.parse("se rechaza con {codigo:d}"))
def rechazo(context, codigo):
    respuestas = context.get("respuestas") or [context["response"]]
    assert all(r.status_code == codigo for r in respuestas), [r.text for r in respuestas]


@then("se informa cuántas evaluaciones y cuántas sesiones en vivo están en curso")
def informa_cantidades(context):
    detalle = context["response"].json()["detail"]
    assert detalle["evaluaciones"] == 1
    assert detalle["sesiones"] == 0


@then("se informa que hay una sesión en vivo en curso")
def informa_sesion(context):
    detalle = context["response"].json()["detail"]
    assert detalle["sesiones"] == 1


@then("el estudiante puede volver a iniciar evaluaciones")
def vuelve_a_iniciar(context):
    aula = _aula(context)
    actividad_id = run(crear_actividad(aula))
    assert run(_iniciar_evaluacion(aula, aula.estudiante, actividad_id)).status_code == 200


@then("queda registrado quién y cuándo la reabrió")
def registro_de_reapertura(context):
    leida = run(_leer(_aula(context)))
    assert leida["cerrada"] is False
    assert leida["reabierta_en"] is not None
    assert leida["reabierta_por_nombre"]


@then("al reabrirla dos veces, la segunda se rechaza con 409")
def reabrir_dos_veces(context):
    aula = _aula(context)
    assert run(_reabrir(aula)).status_code == 200
    assert run(_reabrir(aula)).status_code == 409


@then("la actividad se crea")
def actividad_creada(context):
    assert context["actividad_id"]


@then("el estudiante de la comisión cerrada no puede iniciarla")
def cerrada_no_inicia(context):
    aula = _aula(context)
    assert (
        run(_iniciar_evaluacion(aula, aula.estudiante, context["actividad_id"])).status_code == 422
    )


@then("el estudiante de la comisión abierta sí puede")
def abierta_inicia(context):
    aula = _aula(context)
    respuesta = run(_iniciar_evaluacion(aula, context["otro_estudiante"], context["actividad_id"]))
    assert respuesta.status_code == 200, respuesta.text


@then("los ve y los descarga")
def ve_y_descarga(context):
    assert all(r.status_code == 200 for r in context["respuestas"]), [
        r.text for r in context["respuestas"]
    ]


@then("los estudiantes de la comisión cerrada no figuran entre los destinatarios del aviso")
def sin_aviso(context, correos):
    """Avisan los estudiantes de la comisión abierta y ninguno de la cerrada."""
    aula = _aula(context)

    async def _emails():
        async with unidad_de_trabajo() as session:
            filas = await session.execute(
                text(
                    "SELECT u.email FROM usuario u JOIN inscripcion e ON e.estudiante_id = u.id "
                    "WHERE e.comision_id = CAST(:c AS uuid)"
                ),
                {"c": aula.comision_id},
            )
            return {fila[0] for fila in filas}

    destinatarios = {destinatario for destinatario, _asunto in correos}
    assert destinatarios
    assert not destinatarios & run(_emails())


@then("se rechaza con 422 hasta que se active")
def rechazo_hasta_activar(context):
    assert context["response"].status_code == 422
