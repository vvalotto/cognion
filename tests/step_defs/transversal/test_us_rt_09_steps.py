"""Steps BDD de `US-RT-09`: límite de recuperaciones y envío fuera del request (`@backend`).

Cada acción corre en un solo `asyncio.run`: las tareas de segundo plano viven en el loop donde se
crean, así que el pedido y la espera de lo pendiente tienen que ir juntos.
"""

from __future__ import annotations

import asyncio
import logging
import time
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from httpx import ASGITransport, AsyncClient
from pytest_bdd import given, scenarios, then, when
from sqlalchemy import func, select, text

from src.app import app
from src.identidad.entities.comision import Comision
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.db.models import TokenRecuperacionPasswordModel
from src.identidad.frameworks.limite_de_recuperacion_en_memoria import (
    obtener_limite_de_recuperacion,
)
from src.identidad.frameworks.repositories.comision_repository import SQLAlchemyComisionRepository
from src.identidad.frameworks.repositories.usuario_repository import SQLAlchemyUsuarioRepository
from src.notificaciones import publico
from src.notificaciones.frameworks.adapters import smtp_canal_envio
from src.settings import settings
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import unidad_de_trabajo
from src.shared.frameworks.despachador_de_envios import (
    DespachadorDeEnvios,
    obtener_despachador,
    reiniciar_despachador,
)
from tests._estudiantes import estudiante_en, guardar_usuario

pytestmark = pytest.mark.historia("US-RT-09")

scenarios("../../features/transversal/US-RT-09-recuperacion-y-envio-fuera-del-request.feature")

RUTA = "/identidad/recuperar-password/solicitar"


class _Correo:
    """Reemplaza al envío SMTP: anota lo que sale y puede tardar."""

    def __init__(self) -> None:
        self.demora = 0.0
        self.enviados: list[str] = []

    async def __call__(self, materia_id, destinatario, asunto, cuerpo) -> None:
        await asyncio.sleep(self.demora)
        self.enviados.append(destinatario)


@pytest.fixture
def contexto() -> dict:
    """Estado compartido entre los pasos de un escenario."""
    return {}


@pytest.fixture(autouse=True)
def sin_tokens_al_terminar():
    """Los pedidos dejan tokens de recuperación que frenarían a los pasos que vacían `usuario`."""
    yield

    async def limpiar() -> None:
        async with unidad_de_trabajo() as session:
            await session.execute(text("DELETE FROM token_recuperacion_password"))

    run(limpiar())


@pytest.fixture
def correo(monkeypatch) -> _Correo:
    """El envío SMTP anotado, con el despachador de segundo plano real."""
    anotado = _Correo()
    monkeypatch.setattr(smtp_canal_envio, "enviar_email", anotado)
    monkeypatch.setattr(settings, "envio_modo", "segundo_plano")
    reiniciar_despachador()
    return anotado


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


async def _pedir(email: str, origen: str):
    transport = ASGITransport(app=app, client=(origen, 5000))
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        return await client.post(RUTA, json={"email": email})


async def _crear_docente() -> str:
    async with unidad_de_trabajo() as session:
        docente = Usuario.crear(
            "Docente", f"d.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE
        )
        await SQLAlchemyUsuarioRepository(session).guardar(docente)
    return docente.email


async def _tokens() -> int:
    async with unidad_de_trabajo() as session:
        resultado = await session.execute(
            select(func.count()).select_from(TokenRecuperacionPasswordModel)
        )
        return resultado.scalar_one()


async def _pedidos(email: str, cantidad: int, origen: str = "10.0.0.1") -> None:
    for _ in range(cantidad):
        await _pedir(email, origen)
    await obtener_despachador().esperar_pendientes(5)


def _pedido_de_mas(contexto, correo, email: str, origen: str) -> None:
    async def accion() -> None:
        antes = await _tokens()
        enviados_antes = len(correo.enviados)
        contexto["respuesta"] = await _pedir(email, origen)
        await obtener_despachador().esperar_pendientes(5)
        contexto["tokens_nuevos"] = await _tokens() - antes
        contexto["correos_nuevos"] = len(correo.enviados) - enviados_antes

    run(accion())


def _no_paso_nada(contexto) -> None:
    assert contexto["respuesta"].status_code == 202
    assert contexto["tokens_nuevos"] == 0
    assert contexto["correos_nuevos"] == 0


# --- Escenario 1: el cuarto pedido de un correo ---


@given("una cuenta que ya pidió 3 recuperaciones en los últimos 15 minutos")
def _cuenta_con_tres_pedidos(contexto, correo):
    contexto["email"] = run(_crear_docente())
    run(_pedidos(contexto["email"], 3))


@when("pide una cuarta")
def _pide_una_cuarta(contexto, correo):
    _pedido_de_mas(contexto, correo, contexto["email"], "10.0.0.1")


@then("responde 202 con el mensaje de siempre y no se crea token ni se manda correo")
def _no_crea_ni_manda(contexto):
    _no_paso_nada(contexto)
    assert contexto["respuesta"].json()["mensaje"]


# --- Escenario 2: un origen no recorre correos ---


@given("un origen que ya hizo 10 pedidos de recuperación en 15 minutos con correos distintos")
def _origen_con_diez_pedidos(contexto, correo):
    async def accion() -> None:
        for _ in range(10):
            await _pedir(await _crear_docente(), "10.0.0.9")
        await obtener_despachador().esperar_pendientes(5)

    run(accion())
    contexto["nuevo"] = run(_crear_docente())


@when("hace otro con un correo nuevo")
def _hace_otro(contexto, correo):
    _pedido_de_mas(contexto, correo, contexto["nuevo"], "10.0.0.9")


@then("responde 202 con el mensaje de siempre y no se manda correo")
def _no_manda(contexto):
    _no_paso_nada(contexto)


# --- Escenario 3: pasada la ventana ---


@given("una cuenta que llegó al tope de pedidos")
def _cuenta_al_tope(contexto, correo):
    contexto["email"] = run(_crear_docente())
    run(_pedidos(contexto["email"], 3))


@when("pasan 15 minutos y pide otra recuperación")
def _pasan_quince_minutos(contexto, correo):
    limite = obtener_limite_de_recuperacion()
    base = limite._reloj()
    limite._reloj = lambda: base + 15 * 60 + 1
    contexto["enviados_antes"] = len(correo.enviados)
    run(_pedidos(contexto["email"], 1))


@then("se manda el correo")
def _se_manda(contexto, correo):
    assert len(correo.enviados) == contexto["enviados_antes"] + 1


# --- Escenario 4: el límite no revela si la cuenta existe ---


@given("un correo sin cuenta y otro con cuenta, ambos al tope de pedidos")
def _dos_correos_al_tope(contexto, correo):
    contexto["existente"] = run(_crear_docente())
    contexto["inexistente"] = f"nadie.{uuid.uuid4()}@fiuner.edu.ar"
    run(_pedidos(contexto["existente"], 3, "10.0.0.2"))
    run(_pedidos(contexto["inexistente"], 3, "10.0.0.3"))


@when("se piden dos recuperaciones más")
def _se_piden_dos_mas(contexto, correo):
    async def accion() -> None:
        contexto["r1"] = await _pedir(contexto["existente"], "10.0.0.2")
        contexto["r2"] = await _pedir(contexto["inexistente"], "10.0.0.3")

    run(accion())


@then("las dos respuestas son idénticas")
def _respuestas_identicas(contexto):
    assert contexto["r1"].status_code == contexto["r2"].status_code == 202
    assert contexto["r1"].text == contexto["r2"].text


# --- Escenario 5: la recuperación no espera al correo ---


@given("un servidor de correo que tarda en responder")
def _correo_lento(contexto, correo):
    correo.demora = 0.4


@when("se pide la recuperación de una cuenta existente")
def _se_pide_la_recuperacion(contexto, correo):
    email = run(_crear_docente())

    async def accion() -> None:
        inicio = time.perf_counter()
        contexto["respuesta"] = await _pedir(email, "10.0.0.4")
        contexto["demora"] = time.perf_counter() - inicio
        contexto["enviados_al_responder"] = len(correo.enviados)
        await obtener_despachador().esperar_pendientes(5)
        contexto["enviados_despues"] = len(correo.enviados)

    run(accion())


@then("el pedido responde 202 sin esperar al envío y el correo sale después")
def _responde_sin_esperar(contexto):
    assert contexto["respuesta"].status_code == 202
    assert contexto["demora"] < 0.3
    assert contexto["enviados_al_responder"] == 0
    assert contexto["enviados_despues"] == 1


# --- Escenario 6: 60 avisos ---


@given("una comisión de 60 estudiantes y un canal de correo lento")
def _comision_de_60(contexto, correo):
    correo.demora = 0.2

    async def preparar() -> Comision:
        async with unidad_de_trabajo() as session:
            usuarios = SQLAlchemyUsuarioRepository(session)
            admin = Usuario.crear(
                "Admin", f"a.{uuid.uuid4()}@x.com", "hash", TipoPerfil.ADMINISTRADOR
            )
            await usuarios.guardar(admin)
            comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
            await SQLAlchemyComisionRepository(session).guardar(comision)
            for i in range(60):
                await guardar_usuario(
                    usuarios,
                    estudiante_en(f"E{i}", f"e{i}.{uuid.uuid4()}@x.com", "hash", comision.id),
                )
        return comision

    contexto["comision"] = run(preparar())


@when("el docente crea la actividad")
def _docente_crea_la_actividad(contexto, correo):
    comision = contexto["comision"]
    ahora = datetime.now(UTC)

    async def accion() -> None:
        async with unidad_de_trabajo() as session:
            inicio = time.perf_counter()
            await publico.AvisosDeNotificaciones(session).avisar_apertura(
                uuid.uuid4(),
                comision.materia_id,
                "Ingeniería",
                "Parcial",
                ahora + timedelta(days=2),
                ahora + timedelta(days=3),
                [comision.id],
            )
            contexto["demora"] = time.perf_counter() - inicio
        contexto["enviados_al_responder"] = len(correo.enviados)
        await obtener_despachador().esperar_pendientes(10)
        contexto["enviados_despues"] = len(correo.enviados)

    run(accion())


@then("responde 201 sin esperar a ningún envío y los 60 avisos salen después")
def _sin_esperar_los_60(contexto):
    assert contexto["demora"] < 1.0  # uno por uno serían 12 s
    assert contexto["enviados_al_responder"] < 60
    assert contexto["enviados_despues"] == 60


# --- Escenario 7: un envío que falla ---


@given("un aviso a varios estudiantes y un envío que falla")
def _aviso_con_un_fallo(contexto):
    contexto["despachador"] = DespachadorDeEnvios("segundo_plano", 5)
    contexto["salieron"] = []


@when("se despachan los envíos")
def _se_despachan(contexto, caplog):
    despachador: DespachadorDeEnvios = contexto["despachador"]

    async def falla() -> None:
        raise RuntimeError("SMTP caído")

    async def sale() -> None:
        contexto["salieron"].append(1)

    async def accion() -> None:
        await despachador.despachar(falla, "el correo uno")
        for _ in range(3):
            await despachador.despachar(sale, "otro correo")
        contexto["volvio_antes_de_enviar"] = not contexto["salieron"]
        await despachador.esperar_pendientes(2)

    with caplog.at_level(logging.WARNING):
        run(accion())
    contexto["log"] = caplog.text


@then("los demás llegan, el fallo queda en el log y el request ya había respondido")
def _llegan_los_demas(contexto):
    assert contexto["salieron"] == [1, 1, 1]
    assert "Fallo al enviar el correo uno" in contexto["log"]
    assert contexto["volvio_antes_de_enviar"]


# --- Escenario 8: apagar la aplicación ---


@given("envíos pendientes en el despachador")
def _envios_pendientes(contexto):
    contexto["despachador"] = DespachadorDeEnvios("segundo_plano", 5)


@when("la aplicación se apaga")
def _se_apaga(contexto, caplog):
    despachador: DespachadorDeEnvios = contexto["despachador"]

    async def rapido() -> None:
        await asyncio.sleep(0.01)
        contexto["termino"] = True

    async def eterno() -> None:
        await asyncio.sleep(60)

    async def accion() -> None:
        await despachador.despachar(rapido, "un correo rápido")
        await despachador.despachar(eterno, "un correo que no termina")
        inicio = time.perf_counter()
        await despachador.esperar_pendientes(0.2)
        contexto["espera"] = time.perf_counter() - inicio

    with caplog.at_level(logging.WARNING):
        run(accion())
    contexto["log"] = caplog.text


@then("se esperan hasta 10 segundos y los que no terminan se cancelan y se registran")
def _se_cancelan(contexto):
    assert contexto["termino"]
    assert contexto["espera"] < 2
    assert "Se cancelaron 1 envíos" in contexto["log"]
