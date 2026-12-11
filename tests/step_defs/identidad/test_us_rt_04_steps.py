"""Steps BDD de `US-RT-04`: ingreso, correo de la cuenta y envío SMTP (`@backend`)."""

from __future__ import annotations

import asyncio
import re
import uuid

import pytest
from httpx import ASGITransport, AsyncClient
from pytest_bdd import given, parsers, scenario, then, when

from src.app import app
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.migraciones.correos_en_minusculas import (
    CorreosEnConflicto,
)
from src.identidad.frameworks.repositories.usuario_repository import SQLAlchemyUsuarioRepository
from src.identidad.frameworks.security.password_hasher import BcryptPasswordHasher
from src.settings import settings
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import unidad_de_trabajo
from src.shared.frameworks.smtp import CuentaSmtp, _enviar_sync
from tests.integration.conftest import _limpiar_tablas_identidad
from tests.integration.identidad.api import test_ingreso_y_correo_integration as base
from tests.integration.inc6._helpers import headers_de
from tests.unit.transversal.test_smtp_con_tiempo_limite import _servidor_mudo

pytestmark = pytest.mark.historia("US-RT-04")

FEATURE = "../../features/identidad/US-RT-04-ingreso-correo-y-smtp.feature"
CLAVE = base.CLAVE

ESCENARIOS = [
    "Ráfaga de contraseñas erróneas",
    "Ingreso correcto después de la ráfaga",
    "Ráfaga de contraseñas actuales erróneas al cambiar la contraseña",
    "Contraseña de más de 72 bytes al registrarse",
    "Ingreso con una contraseña de más de 72 bytes",
    "Correo con mayúsculas",
    "Correo repetido en mayúsculas",
    "Correo sin arroba",
    "Nombre demasiado largo al editar una cuenta",
    "Migración a minúsculas",
    "Migración con correos que colisionan",
    "Envío contra un servidor que no responde",
]


def _registrar(nombre: str) -> None:
    def prueba() -> None:
        pass

    prueba.__name__ = "test_" + re.sub(r"\W+", "_", nombre.lower())
    globals()[prueba.__name__] = scenario(FEATURE, nombre)(prueba)


for _nombre in ESCENARIOS:
    _registrar(_nombre)


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture(autouse=True)
def base_limpia():
    """Vacía la identidad antes y después, y deja la restricción de correos puesta."""
    run(_limpiar_tablas_identidad())
    yield
    run(_limpiar_tablas_identidad())
    run(base._migrar())


@pytest.fixture
def ctx():
    """Estado compartido entre los pasos de un escenario."""
    return {}


async def _crear_docente(email: str | None = None) -> Usuario:
    async with unidad_de_trabajo() as session:
        usuario = Usuario.crear(
            "Docente",
            email or f"docente.{uuid.uuid4()}@fiuner.edu.ar",
            BcryptPasswordHasher().hash(CLAVE),
            TipoPerfil.DOCENTE,
        )
        await SQLAlchemyUsuarioRepository(session).guardar(usuario)
    return usuario


async def _post_admin(cuerpo: dict):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        return await client.post(
            "/usuarios",
            headers=headers_de(uuid.uuid4(), TipoPerfil.ADMINISTRADOR),
            json=cuerpo,
        )


# --- Pasos comunes ---


@given("un docente con cuenta")
@given("una cuenta existente")
def _docente(ctx):
    ctx["docente"] = run(_crear_docente())


@given("un docente con sesión iniciada")
def _docente_con_sesion(ctx):
    ctx["docente"] = run(_crear_docente())


@given("una cuenta bloqueada por una ráfaga de intentos")
def _bloqueada(ctx):
    ctx["docente"] = run(_crear_docente())
    run(base._rafaga(30, lambda c: base._ingresar(c, ctx["docente"].email, "incorrecta")))


@when("se envía")
def _enviar(ctx):
    ctx["respuesta"] = run(_post_admin(ctx["cuerpo"]))


# --- A. Ráfagas ---


@when("llegan 30 intentos de ingreso con contraseña errónea a la vez")
def _rafaga_login(ctx):
    email = ctx["docente"].email
    ctx["respuestas"] = run(base._rafaga(30, lambda c: base._ingresar(c, email, "incorrecta")))


@then(
    "el contador cuenta todos los intentos que se procesaron (no queda en 1) y la cuenta bloqueada"
)
def _contador_login(ctx):
    intentos, _, bloqueada = run(base._contadores(ctx["docente"].id))
    assert bloqueada is True
    assert intentos >= 3
    assert intentos == sum(1 for r in ctx["respuestas"] if r.status_code == 401)


@when("se ingresa con la contraseña correcta")
def _ingresa_bien(ctx):
    async def ingresar():
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            return await base._ingresar(client, ctx["docente"].email, CLAVE)

    ctx["respuesta"] = run(ingresar())


@then("se rechaza por cuenta bloqueada")
def _rechazada_por_bloqueo(ctx):
    assert ctx["respuesta"].status_code == 403, ctx["respuesta"].text


@when("llegan 30 cambios de contraseña con la actual errónea a la vez")
def _rafaga_cambio(ctx):
    headers = headers_de(ctx["docente"].id, TipoPerfil.DOCENTE)

    async def cambiar(client: AsyncClient):
        return await client.put(
            "/usuarios/me/password",
            headers=headers,
            json={"password_actual": "incorrecta", "password_nueva": "Nueva#Clave-2027"},
        )

    ctx["respuestas"] = run(base._rafaga(30, cambiar))


@then("el contador de cambio cuenta todos los intentos que se procesaron y la cuenta bloqueada")
def _contador_cambio(ctx):
    _, intentos, bloqueada = run(base._contadores(ctx["docente"].id))
    assert bloqueada is True
    assert intentos >= 3
    assert intentos == sum(1 for r in ctx["respuestas"] if r.status_code == 401)


# --- B. Contraseña máxima ---


@given("un alta con una contraseña de 84 caracteres")
def _alta_clave_larga(ctx):
    ctx["cuerpo"] = {
        "nombre": "Larga",
        "email": f"larga.{uuid.uuid4()}@fiuner.edu.ar",
        "password": "Aa1!" + "x" * 80,
        "perfil": "docente",
    }


@then("responde 422 con el mensaje del máximo y no crea la cuenta")
def _422_maximo(ctx):
    assert ctx["respuesta"].status_code == 422, ctx["respuesta"].text
    assert "72" in ctx["respuesta"].text

    async def contar():
        async with unidad_de_trabajo() as session:
            return await SQLAlchemyUsuarioRepository(session).existe_email(ctx["cuerpo"]["email"])

    assert run(contar()) is False


@when("se ingresa con una contraseña de 84 caracteres")
def _ingresa_larga(ctx):
    async def ingresar():
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            return await base._ingresar(client, ctx["docente"].email, "Aa1!" + "x" * 80)

    ctx["respuesta"] = run(ingresar())


@then("responde 401 y cuenta como intento fallido")
def _401_y_cuenta(ctx):
    assert ctx["respuesta"].status_code == 401, ctx["respuesta"].text
    assert run(base._contadores(ctx["docente"].id))[0] == 1


# --- C. Correo ---


@given(parsers.parse("una cuenta con correo {correo}"))
def _cuenta_con_correo(ctx, correo):
    ctx["docente"] = run(_crear_docente(correo))


@when(parsers.parse("se ingresa con {correo} y la contraseña correcta"))
def _ingresa_con_correo(ctx, correo):
    async def ingresar():
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            return await base._ingresar(client, correo, CLAVE)

    ctx["respuesta"] = run(ingresar())


@then("el ingreso es exitoso")
def _ingreso_ok(ctx):
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text


@when(parsers.parse("se da de alta otra con {correo}"))
def _alta_con_correo(ctx, correo):
    ctx["respuesta"] = run(
        _post_admin({"nombre": "Otra", "email": correo, "password": CLAVE, "perfil": "docente"})
    )


@then("responde que el correo ya está registrado")
def _ya_registrado(ctx):
    assert ctx["respuesta"].status_code == 409, ctx["respuesta"].text


@given(parsers.parse('un alta con el correo "{correo}"'))
def _alta_con_correo_invalido(ctx, correo):
    ctx["cuerpo"] = {"nombre": "Ana", "email": correo, "password": CLAVE, "perfil": "docente"}


@then("responde 422 y no crea la cuenta")
def _422_sin_cuenta(ctx):
    assert ctx["respuesta"].status_code == 422, ctx["respuesta"].text

    async def contar():
        async with unidad_de_trabajo() as session:
            return await SQLAlchemyUsuarioRepository(session).existe_email(ctx["cuerpo"]["email"])

    assert run(contar()) is False


@when("se edita con un nombre de 300 caracteres")
def _edita_nombre_largo(ctx):
    async def editar():
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            return await client.patch(
                f"/usuarios/{ctx['docente'].id}",
                headers=headers_de(uuid.uuid4(), TipoPerfil.ADMINISTRADOR),
                json={"nombre": "N" * 300, "email": ctx["docente"].email},
            )

    ctx["respuesta"] = run(editar())


@then("responde 422 y no 500")
def _422_no_500(ctx):
    assert ctx["respuesta"].status_code == 422, ctx["respuesta"].text


# --- Migración ---


@given("cuentas con correos con mayúsculas y sin colisiones")
def _sin_colisiones(ctx):
    run(base._sin_restriccion_para_sembrar())
    run(base._insertar("Ana@X.com"))
    run(base._insertar("beto@x.com"))


@given("dos cuentas Ana@x.com y ana@x.com")
def _con_colisiones(ctx):
    run(base._sin_restriccion_para_sembrar())
    ctx["cuentas"] = {run(base._insertar("Ana@x.com")), run(base._insertar("ana@x.com"))}


@when("corre la migración")
def _corre_migracion(ctx):
    try:
        run(base._migrar())
        ctx["error"] = None
    except CorreosEnConflicto as error:
        ctx["error"] = error


@then("todos los correos quedan en minúsculas")
def _en_minusculas(ctx):
    assert ctx["error"] is None
    assert run(base._correos()) == {"ana@x.com", "beto@x.com"}


@then("aborta, no cambia nada y lista las dos cuentas")
def _aborta(ctx):
    assert isinstance(ctx["error"], CorreosEnConflicto)
    assert set(ctx["error"].conflictos["ana@x.com"]) == ctx["cuentas"]
    assert run(base._correos()) == {"Ana@x.com", "ana@x.com"}


# --- D. SMTP ---


@given("un servidor que acepta la conexión y no contesta")
def _servidor_que_no_contesta(ctx, monkeypatch):
    servidor, puerto = _servidor_mudo()
    ctx["servidor"] = servidor
    ctx["cuenta"] = CuentaSmtp("127.0.0.1", puerto, "", "", "no-responder@cognion.local")
    monkeypatch.setattr(settings, "smtp_timeout_segundos", 1)


@when("se envía un correo")
def _envia_correo(ctx):
    import time

    inicio = time.monotonic()
    try:
        _enviar_sync(ctx["cuenta"], "ana@x.com", "Asunto", "Cuerpo")
        ctx["error"] = None
    except OSError as error:
        ctx["error"] = error
    finally:
        ctx["servidor"].close()
    ctx["demora"] = time.monotonic() - inicio


@then("falla dentro del tiempo límite configurado")
def _falla_a_tiempo(ctx):
    assert isinstance(ctx["error"], OSError)
    assert ctx["demora"] < 5
