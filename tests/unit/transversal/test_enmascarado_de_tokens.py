"""El log de acceso enmascara los tokens que viajan en la query y en la ruta (`US-ADJ-64`, `US-13.3.4`)."""

from __future__ import annotations

import logging

import pytest

from src.shared.frameworks.logging_config import FiltroTokens, enmascarar_tokens

_TOKEN = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789abcdefg"  # 43 caracteres, como `token_urlsafe(32)`


def test_enmascara_el_token_de_la_query() -> None:
    """El valor de `token=` se reemplaza por `***`."""
    assert enmascarar_tokens(f"GET /canal?token={_TOKEN}&x=1") == "GET /canal?token=***&x=1"


@pytest.mark.parametrize("prefijo", ["/api", ""])
def test_enmascara_el_token_de_recuperacion_de_password(prefijo: str) -> None:
    """`/recuperar-password/<token>` queda enmascarado, con y sin el prefijo `/api`."""
    linea = f'"GET {prefijo}/recuperar-password/{_TOKEN} HTTP/1.1" 200'
    assert enmascarar_tokens(linea) == f'"GET {prefijo}/recuperar-password/*** HTTP/1.1" 200'


def test_las_rutas_de_la_api_de_recuperacion_no_se_tocan() -> None:
    """`/solicitar` y `/confirmar` no son tokens."""
    linea = '"POST /api/identidad/recuperar-password/solicitar HTTP/1.1" 202'
    assert enmascarar_tokens(linea) == linea


def test_el_filtro_sanea_los_argumentos_como_lo_hace_uvicorn() -> None:
    """`uvicorn` pasa la ruta como argumento (`%s`): el mensaje formateado no trae el token."""
    registro = logging.LogRecord(
        "uvicorn.access",
        logging.INFO,
        __file__,
        1,
        '%s - "%s %s HTTP/%s" %d',
        ("1.2.3.4:5", "GET", f"/recuperar-password/{_TOKEN}", "1.1", 404),
        None,
    )
    assert FiltroTokens().filter(registro) is True
    assert registro.getMessage() == '1.2.3.4:5 - "GET /recuperar-password/*** HTTP/1.1" 404'
    assert _TOKEN not in registro.getMessage()
