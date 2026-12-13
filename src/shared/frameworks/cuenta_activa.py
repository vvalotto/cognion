"""Comprobación de cuenta activa en cada pedido autenticado (`US-RT-08`, `ADR-013` enmendado).

`shared` no importa de ningún contexto: la respuesta sale de Identidad por una `Conexion` que
registra `src/composicion/` al armar la aplicación (`ADR-033`).
"""

from __future__ import annotations

from src.shared.entities.ports.cuenta_activa_port import CuentaActivaPort
from src.shared.frameworks.conexiones import Conexion
from src.shared.frameworks.db import SessionDep

CUENTA_ACTIVA: Conexion[CuentaActivaPort] = Conexion(
    "cuenta activa (la registra `src/composicion/` con la interfaz pública de Identidad)"
)


def get_cuenta_activa_port(session: SessionDep) -> CuentaActivaPort:
    """Dependency de FastAPI: el puerto armado sobre la sesión del pedido."""
    return CUENTA_ACTIVA.obtener(session)
