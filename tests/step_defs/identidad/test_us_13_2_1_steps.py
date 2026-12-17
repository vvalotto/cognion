"""Steps BDD de `US-13.2.1`: registro de estudiante sin materia, contra la API."""

from __future__ import annotations

import asyncio
import uuid
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from src.notificaciones.frameworks.adapters.smtp_canal_envio import SmtpCanalEnvio
from src.shared.entities.tipo_perfil import TipoPerfil
from tests.integration.identidad.api._apoyo_de_alta_y_baja import (
    CLAVE,
    admin_suelto,
    contar,
    crear_aula,
    invitar,
    limpiar_todo,
    pedir,
    registrar,
)
from tests.integration.inc6._helpers import headers_de
from tests.step_defs.actividad_evaluativa._eliminacion_api import crear_actividad, preparar_aula

pytestmark = pytest.mark.historia("US-13.2.1")

scenarios("../../features/identidad/US-13.2.1-registro-sin-materia.feature")

DEBIL = "todominusculas"


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture(autouse=True)
def base_limpia():
    run(limpiar_todo())
    yield
    run(limpiar_todo())


@pytest.fixture
def ctx() -> dict[str, Any]:
    return {"email": f"ana.{uuid.uuid4()}@fiuner.edu.ar"}


@pytest.fixture(autouse=True)
def correos(monkeypatch) -> list[str]:
    """Destinatario de cada correo que la aplicación intenta enviar."""
    enviados: list[str] = []

    async def enviar(self, destinatario_email, asunto, cuerpo, materia_id=None):
        enviados.append(destinatario_email)

    monkeypatch.setattr(SmtpCanalEnvio, "enviar", enviar)
    return enviados


def _registrarse(ctx, *, email: str | None = None, password: str = CLAVE, **extra):
    cuerpo = {"nombre": "Ana", "email": email or ctx["email"], "password": password, **extra}
    ctx["respuesta"] = run(pedir("POST", "/identidad/autoregistro/estudiante", json=cuerpo))
    return ctx["respuesta"]


def _alta(ctx, headers: dict[str, str], password: str = CLAVE):
    cuerpo = {"nombre": "Ana", "email": ctx["email"], "password": password, "perfil": "estudiante"}
    ctx["respuesta"] = run(pedir("POST", "/usuarios", headers, json=cuerpo))


def _cuentas_con(email: str) -> int:
    return run(contar("usuario", "email = :email", email=email))


def _sin_inscripciones(ctx) -> None:
    assert ctx["respuesta"].status_code == 201, ctx["respuesta"].text
    estudiante = ctx["respuesta"].json()["id"]
    assert run(contar("estudiante", "id = CAST(:id AS uuid)", id=estudiante)) == 1
    assert run(contar("inscripcion", "estudiante_id = CAST(:id AS uuid)", id=estudiante)) == 0


def _ingresar(ctx):
    respuesta = run(
        pedir("POST", "/identidad/login", json={"email": ctx["email"], "password": CLAVE})
    )
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


# --- A. Autoregistro ---


@given("un correo que no está registrado")
def correo_libre(ctx):
    assert _cuentas_con(ctx["email"]) == 0


@when("una persona se registra como estudiante con su nombre, ese correo y una contraseña válida")
def se_registra(ctx):
    _registrarse(ctx)


@then("se crea su cuenta activa, sin ninguna inscripción")
def cuenta_activa_sin_inscripciones(ctx):
    _sin_inscripciones(ctx)


@then("puede iniciar sesión con ese correo y esa contraseña")
def puede_ingresar(ctx):
    assert _ingresar(ctx)["rol"] == "estudiante"


@given("un sistema sin materias ni comisiones")
def sistema_vacio():
    assert run(contar("comision")) == 0


@when("una persona se registra como estudiante con datos válidos")
def se_registra_con_datos_validos(ctx):
    _registrarse(ctx)


@then("se crea su cuenta")
def se_crea(ctx):
    _sin_inscripciones(ctx)


@given("una cuenta registrada con un correo")
def cuenta_previa(ctx):
    assert _registrarse(ctx).status_code == 201


@when("otra persona se registra como estudiante con ese correo")
def otra_con_ese_correo(ctx):
    _registrarse(ctx)


@then("el registro se rechaza porque el correo está en uso")
def rechazo_por_correo(ctx):
    assert ctx["respuesta"].status_code == 409


@then("no se crea una segunda cuenta")
def una_sola(ctx):
    assert _cuentas_con(ctx["email"]) == 1


@when("una persona se registra como estudiante con una contraseña débil")
def se_registra_con_clave_debil(ctx):
    _registrarse(ctx, password=DEBIL)


@then("el registro se rechaza por la contraseña")
def rechazo_por_clave(ctx):
    assert ctx["respuesta"].status_code == 422


@then("no se crea ninguna cuenta con ese correo")
def ninguna_cuenta(ctx):
    assert _cuentas_con(ctx["email"]) == 0


@given("una comisión abierta")
def comision_abierta(ctx):
    ctx["aula"] = run(crear_aula())


@when("una persona se registra como estudiante mandando el identificador de esa comisión")
def cliente_viejo(ctx):
    _registrarse(ctx, comision_id=ctx["aula"].comision_id)


@then("se crea su cuenta, sin ninguna inscripción")
def cuenta_sin_inscripciones(ctx):
    _sin_inscripciones(ctx)


@then("no figura entre los estudiantes de esa comisión")
def no_figura(ctx):
    comision = ctx["aula"].comision_id
    assert run(contar("inscripcion", "comision_id = CAST(:c AS uuid)", c=comision)) == 0


@given("una materia con una comisión abierta")
def materia_con_comision(ctx):
    ctx["aula"] = run(crear_aula())


@when("alguien sin sesión pide la lista de materias del autoregistro")
def pide_materias(ctx):
    ctx["respuesta"] = run(pedir("GET", "/identidad/autoregistro/materias"))


@when("alguien sin sesión pide las comisiones de esa materia para el autoregistro")
def pide_comisiones(ctx):
    ruta = f"/identidad/autoregistro/materias/{ctx['aula'].materia_id}/comisiones"
    ctx["respuesta"] = run(pedir("GET", ruta))


@then("recibe que ese recurso no existe")
def no_existe(ctx):
    assert ctx["respuesta"].status_code == 404


# --- B. Alta por el administrador ---


@given("un administrador con sesión iniciada")
def administrador(ctx):
    ctx["headers"] = admin_suelto()


@given("un administrador con sesión iniciada y una cuenta registrada con un correo")
def administrador_y_cuenta(ctx):
    ctx["headers"] = admin_suelto()
    assert _registrarse(ctx).status_code == 201


@when("crea una cuenta con perfil estudiante")
def crea_estudiante(ctx):
    _alta(ctx, ctx["headers"])


@then("se crea la cuenta, sin ninguna inscripción")
def alta_sin_inscripciones(ctx):
    _sin_inscripciones(ctx)


@then("esa persona puede iniciar sesión como estudiante")
def ingresa_como_estudiante(ctx):
    assert _ingresar(ctx)["rol"] == "estudiante"


@when("crea una cuenta con perfil estudiante y ese correo")
def crea_con_correo_ocupado(ctx):
    _alta(ctx, ctx["headers"])


@then("el alta se rechaza porque el correo está en uso")
def alta_rechazada_por_correo(ctx):
    assert ctx["respuesta"].status_code == 409


@when("crea una cuenta con perfil estudiante y una contraseña débil")
def crea_con_clave_debil(ctx):
    _alta(ctx, ctx["headers"], password=DEBIL)


@then("el alta se rechaza por la contraseña")
def alta_rechazada_por_clave(ctx):
    assert ctx["respuesta"].status_code == 422
    assert _cuentas_con(ctx["email"]) == 0


@given(parsers.re(r"un (?P<rol>docente|estudiante) con sesión iniciada"))
def con_rol(ctx, rol):
    ctx["headers"] = headers_de(uuid.uuid4(), TipoPerfil(rol))


@when("intenta crear una cuenta con perfil estudiante")
def intenta_crear(ctx):
    _alta(ctx, ctx["headers"])


@then("el alta se rechaza por falta de permiso")
def alta_sin_permiso(ctx):
    assert ctx["respuesta"].status_code in (401, 403)
    assert _cuentas_con(ctx["email"]) == 0


# --- C. Una cuenta sin inscripciones ---


@given("un estudiante recién registrado")
def recien_registrado(ctx):
    assert _registrarse(ctx).status_code == 201
    token = _ingresar(ctx)["access_token"]
    ctx["estudiante"] = {"Authorization": f"Bearer {token}"}


@given("una actividad abierta dirigida a una comisión")
def actividad_abierta(ctx):
    ctx["aula"] = run(preparar_aula())
    ctx["actividad"] = run(crear_actividad(ctx["aula"]))


@when("lista sus materias y sus actividades")
def lista(ctx):
    ctx["materias"] = run(pedir("GET", "/identidad/estudiante/materias", ctx["estudiante"]))
    ctx["actividades"] = run(
        pedir(
            "GET",
            "/actividades/mis-actividades",
            ctx["estudiante"],
            params={"materia_id": ctx["aula"].materia_id},
        )
    )


@then("recibe las dos listas vacías")
def listas_vacias(ctx):
    assert ctx["materias"].status_code == 200 and ctx["materias"].json() == []
    assert ctx["actividades"].status_code == 200, ctx["actividades"].text
    assert ctx["actividades"].json() == []


@when("intenta iniciar esa actividad")
def intenta_iniciar(ctx):
    ctx["respuesta"] = run(
        pedir("POST", "/evaluaciones", ctx["estudiante"], json={"actividad_id": ctx["actividad"]})
    )


@then("el inicio se rechaza porque no pertenece a la actividad")
def inicio_rechazado(ctx):
    assert ctx["respuesta"].status_code == 403, ctx["respuesta"].text


@given("otro estudiante inscripto en una comisión abierta")
def otro_inscripto(ctx):
    ctx["aula"] = run(preparar_aula())


@when("el docente crea una actividad para esa comisión")
def docente_crea(ctx, correos):
    correos.clear()
    run(crear_actividad(ctx["aula"]))


@then("el aviso le llega solo al estudiante inscripto")
def aviso_solo_al_inscripto(ctx, correos):
    inscriptos = run(
        contar("inscripcion", "comision_id = CAST(:c AS uuid)", c=ctx["aula"].comision_id)
    )
    assert inscriptos > 0 and len(correos) == inscriptos
    assert ctx["email"] not in correos


# --- D. Lo que no cambia ---


@given("un link de invitación vigente de una comisión abierta")
def link_vigente(ctx):
    ctx["aula"] = run(crear_aula())
    ctx["invitacion"] = run(invitar(ctx["aula"]))


@when("una persona se registra con ese link")
def se_registra_con_link(ctx):
    ctx["respuesta"] = run(registrar(ctx["invitacion"]["token"]))


@then("queda inscripta en esa comisión")
def queda_inscripta(ctx):
    assert ctx["respuesta"].status_code == 201, ctx["respuesta"].text
    comision = ctx["aula"].comision_id
    assert run(contar("inscripcion", "comision_id = CAST(:c AS uuid)", c=comision)) == 1
