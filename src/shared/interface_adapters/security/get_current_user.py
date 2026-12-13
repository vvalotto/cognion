"""Dependency FastAPI que resuelve el usuario autenticado a partir del JWT recibido."""

from __future__ import annotations

from collections.abc import Awaitable, Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.shared.entities.errors import JWTExpirado, JWTInvalido
from src.shared.entities.jwt import JWTPayload
from src.shared.entities.ports.cuenta_activa_port import CuentaActivaPort
from src.shared.entities.ports.jwt_issuer_port import JWTIssuerPort

_bearer_scheme = HTTPBearer(auto_error=False)


def build_get_current_user(
    jwt_issuer: JWTIssuerPort,
    cuenta_activa: Callable[..., CuentaActivaPort],
) -> Callable[..., Awaitable[JWTPayload]]:
    """Arma la dependency `get_current_user` ligada al `JWTIssuerPort` concreto recibido.

    `cuenta_activa` es la dependency que entrega el `CuentaActivaPort` del pedido: con cada
    pedido se comprueba que la cuenta del token sigue existiendo y no fue dada de baja (`US-RT-08`,
    enmienda de `ADR-013`); la baja corta la sesión sin esperar a que venza el token.

    `jwt_issuer` se recibe como parámetro (la abstracción, no `PyJWTIssuer`) para que este
    módulo de `interface_adapters` no importe `frameworks` — el wiring con la implementación
    concreta ocurre en el composition root de cada BC (`frameworks/dependencies.py`).
    """

    async def get_current_user(
        credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
        cuentas: CuentaActivaPort = Depends(cuenta_activa),
    ) -> JWTPayload:
        """Decodifica el JWT; 401 si falta, no es válido o la cuenta no está activa."""
        if credentials is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No autenticado.")
        try:
            payload = jwt_issuer.verificar(credentials.credentials)
        except (JWTInvalido, JWTExpirado) as exc:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc
        if not await cuentas.esta_activa(payload.usuario_id):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No autenticado.")
        return payload

    return get_current_user
