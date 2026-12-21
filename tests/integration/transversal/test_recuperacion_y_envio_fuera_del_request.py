"""`US-RT-09` contra la API y la base: límite de recuperaciones y envío fuera del request."""

from __future__ import annotations

import asyncio
import time
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from httpx import ASGITransport, AsyncClient

from src.app import app
from src.identidad.entities.comision import Comision
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.repositories.comision_repository import SQLAlchemyComisionRepository
from src.identidad.frameworks.repositories.usuario_repository import SQLAlchemyUsuarioRepository
from src.notificaciones import publico
from src.notificaciones.frameworks.adapters import smtp_canal_envio
from src.settings import settings
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.despachador_de_envios import (
    obtener_despachador,
    reiniciar_despachador,
)
from tests._estudiantes import estudiante_en, guardar_usuario

pytestmark = pytest.mark.historia("US-RT-09")

MENSAJE = "/identidad/recuperar-password/solicitar"


class _Correo:
    """Reemplaza al envío SMTP: anota lo que sale y puede tardar."""

    def __init__(self, demora: float = 0.0) -> None:
        self.demora = demora
        self.enviados: list[str] = []

    async def __call__(self, materia_id, destinatario, asunto, cuerpo) -> None:
        await asyncio.sleep(self.demora)
        self.enviados.append(destinatario)


@pytest.fixture
def correo(monkeypatch) -> _Correo:
    """El envío SMTP anotado, con el despachador de segundo plano real."""
    anotado = _Correo()
    monkeypatch.setattr(smtp_canal_envio, "enviar_email", anotado)
    monkeypatch.setattr(settings, "envio_modo", "segundo_plano")
    reiniciar_despachador()
    return anotado


async def _pedir_recuperacion(email: str, origen: str = "10.0.0.1"):
    transport = ASGITransport(app=app, client=(origen, 5000))
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        return await client.post(MENSAJE, json={"email": email})


async def _docente(session) -> str:
    docente = Usuario.crear(
        "Docente", f"d.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE
    )
    await SQLAlchemyUsuarioRepository(session).guardar(docente)
    await session.commit()
    return docente.email


async def test_el_cuarto_pedido_de_un_correo_responde_igual_y_no_manda_nada(session, correo):
    email = await _docente(session)
    respuestas = [await _pedir_recuperacion(email, f"10.0.0.{i}") for i in range(4)]
    await obtener_despachador().esperar_pendientes(5)

    assert {r.status_code for r in respuestas} == {202}
    assert len({r.text for r in respuestas}) == 1
    assert correo.enviados == [email] * 3


async def test_un_origen_no_puede_recorrer_correos(session, correo):
    emails = [await _docente(session) for _ in range(11)]
    for email in emails:
        assert (await _pedir_recuperacion(email)).status_code == 202
    await obtener_despachador().esperar_pendientes(5)

    assert len(correo.enviados) == 10


async def test_el_limite_no_revela_si_la_cuenta_existe(session, correo):
    existente = await _docente(session)
    inexistente = f"nadie.{uuid.uuid4()}@fiuner.edu.ar"
    for _ in range(3):
        await _pedir_recuperacion(existente, "10.0.0.2")
        await _pedir_recuperacion(inexistente, "10.0.0.3")

    de_mas = [
        await _pedir_recuperacion(existente, "10.0.0.2"),
        await _pedir_recuperacion(inexistente, "10.0.0.3"),
    ]

    assert de_mas[0].status_code == de_mas[1].status_code == 202
    assert de_mas[0].text == de_mas[1].text


async def test_la_recuperacion_responde_sin_esperar_al_correo(session, correo):
    correo.demora = 0.4
    email = await _docente(session)

    inicio = time.perf_counter()
    respuesta = await _pedir_recuperacion(email)
    demora = time.perf_counter() - inicio

    assert respuesta.status_code == 202
    assert demora < 0.3
    assert correo.enviados == []
    await obtener_despachador().esperar_pendientes(5)
    assert correo.enviados == [email]


async def test_el_aviso_de_una_actividad_no_espera_a_los_60_correos(session, correo):
    correo.demora = 0.2
    usuarios = SQLAlchemyUsuarioRepository(session)
    admin = Usuario.crear("Admin", f"a.{uuid.uuid4()}@x.com", "hash", TipoPerfil.ADMINISTRADOR)
    await usuarios.guardar(admin)
    comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
    await SQLAlchemyComisionRepository(session).guardar(comision)
    for i in range(60):
        await guardar_usuario(
            usuarios, estudiante_en(f"E{i}", f"e{i}.{uuid.uuid4()}@x.com", "hash", comision.id)
        )
    await session.commit()
    ahora = datetime.now(UTC)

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
    demora = time.perf_counter() - inicio

    assert demora < 1.0  # esperando uno por uno serían 60 x 0,2 s = 12 s
    assert len(correo.enviados) < 60
    await obtener_despachador().esperar_pendientes(10)
    assert len(correo.enviados) == 60
