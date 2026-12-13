"""Cuentas en los tests: por defecto todo token vale; `cuentas_reales()` pide la comprobación real.

Casi toda la suite fabrica tokens con identificadores inventados, sin cuenta en la base. Desde
`US-RT-08` cada pedido comprueba que la cuenta existe y no está de baja, así que el `conftest`
registra una conexión que dice «activa» para todos, y solo los tests que prueban esa regla piden la
verdadera con `cuentas_reales()`.
"""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from uuid import UUID

from src.shared.entities.ports.cuenta_activa_port import CuentaActivaPort
from src.shared.frameworks.cuenta_activa import CUENTA_ACTIVA


class TodasActivas(CuentaActivaPort):
    """Toda cuenta está activa: lo que asumían los tests antes de comprobarla."""

    async def esta_activa(self, usuario_id: UUID) -> bool:
        """Siempre `True`."""
        return True


def todas_activas() -> None:
    """Registra la conexión permisiva."""
    CUENTA_ACTIVA.registrar(lambda session: TodasActivas())


@contextmanager
def cuentas_reales() -> Iterator[None]:
    """Vuelve a la comprobación real contra Identidad mientras dura el bloque."""
    from src.composicion import conectar_contextos

    conectar_contextos()
    try:
        yield
    finally:
        todas_activas()
