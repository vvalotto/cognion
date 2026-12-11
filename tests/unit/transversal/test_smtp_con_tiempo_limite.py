"""`US-RT-04`, `NOT-DI-02`: un servidor de correo que acepta la conexión y no responde no cuelga el envío."""

from __future__ import annotations

import socket
import threading
import time

import pytest

from src.settings import settings
from src.shared.frameworks.smtp import CuentaSmtp, _enviar_sync

pytestmark = pytest.mark.historia("US-RT-04")


def _servidor_mudo() -> tuple[socket.socket, int]:
    """Un socket que acepta conexiones y no dice nada."""
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.bind(("127.0.0.1", 0))
    servidor.listen(5)
    aceptadas: list[socket.socket] = []

    def aceptar() -> None:
        try:
            while True:
                conexion, _ = servidor.accept()
                aceptadas.append(conexion)
        except OSError:
            return

    threading.Thread(target=aceptar, daemon=True).start()
    return servidor, servidor.getsockname()[1]


def test_el_envio_falla_dentro_del_tiempo_limite_con_un_servidor_que_no_responde(monkeypatch):
    servidor, puerto = _servidor_mudo()
    monkeypatch.setattr(settings, "smtp_timeout_segundos", 1)
    cuenta = CuentaSmtp("127.0.0.1", puerto, "", "", "no-responder@cognion.local")
    try:
        inicio = time.monotonic()
        with pytest.raises(OSError):  # TimeoutError es un OSError
            _enviar_sync(cuenta, "ana@x.com", "Asunto", "Cuerpo")
        assert time.monotonic() - inicio < 5
    finally:
        servidor.close()


def test_el_tiempo_limite_por_defecto_es_de_10_segundos():
    from src.settings import Settings

    assert Settings.model_fields["smtp_timeout_segundos"].default == 10
