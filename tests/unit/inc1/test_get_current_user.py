from uuid import uuid4

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from src.shared.entities.errors import JWTExpirado, JWTInvalido
from src.shared.entities.jwt import JWTPayload
from src.shared.entities.ports.cuenta_activa_port import CuentaActivaPort
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.interface_adapters.security.get_current_user import build_get_current_user
from tests.unit.inc1._fakes import FakeJWTIssuer


class _Cuentas(CuentaActivaPort):
    """Cuentas activas salvo las que se indiquen como dadas de baja."""

    def __init__(self, activa: bool = True) -> None:
        self.activa = activa

    async def esta_activa(self, usuario_id) -> bool:
        return self.activa


def _construir(fake_issuer, activa: bool = True):
    cuentas = _Cuentas(activa)
    return build_get_current_user(fake_issuer, lambda: cuentas), cuentas


class TestGetCurrentUser:
    async def test_token_valido_resuelve_payload(self):
        payload = JWTPayload(usuario_id=uuid4(), rol=TipoPerfil.DOCENTE)
        fake_issuer = FakeJWTIssuer()
        fake_issuer.payload_a_devolver = payload
        get_current_user, cuentas = _construir(fake_issuer)
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="token-valido")

        resultado = await get_current_user(credentials, cuentas)

        assert resultado == payload

    async def test_sin_header_authorization_responde_401(self):
        fake_issuer = FakeJWTIssuer()
        get_current_user, cuentas = _construir(fake_issuer)

        with pytest.raises(HTTPException) as exc_info:
            await get_current_user(None, cuentas)

        assert exc_info.value.status_code == 401

    async def test_token_invalido_responde_401(self):
        fake_issuer = FakeJWTIssuer()
        fake_issuer.excepcion_a_levantar = JWTInvalido()
        get_current_user, cuentas = _construir(fake_issuer)
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="token-malo")

        with pytest.raises(HTTPException) as exc_info:
            await get_current_user(credentials, cuentas)

        assert exc_info.value.status_code == 401

    async def test_token_expirado_responde_401(self):
        fake_issuer = FakeJWTIssuer()
        fake_issuer.excepcion_a_levantar = JWTExpirado()
        get_current_user, cuentas = _construir(fake_issuer)
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="token-expirado")

        with pytest.raises(HTTPException) as exc_info:
            await get_current_user(credentials, cuentas)

        assert exc_info.value.status_code == 401

    async def test_una_cuenta_dada_de_baja_responde_401(self):
        fake_issuer = FakeJWTIssuer()
        fake_issuer.payload_a_devolver = JWTPayload(usuario_id=uuid4(), rol=TipoPerfil.DOCENTE)
        get_current_user, cuentas = _construir(fake_issuer, activa=False)
        credentials = HTTPAuthorizationCredentials(scheme="Bearer", credentials="token-valido")

        with pytest.raises(HTTPException) as exc_info:
            await get_current_user(credentials, cuentas)

        assert exc_info.value.status_code == 401
