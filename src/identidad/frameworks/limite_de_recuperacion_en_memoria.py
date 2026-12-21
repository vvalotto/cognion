"""Límite de pedidos de recuperación en memoria del proceso (`US-RT-09`, `IM-05`).

Ventana deslizante por correo y por origen. Vive en el proceso: se pierde al reiniciar y no se
comparte entre procesos, algo que la aplicación no tiene (un solo proceso).
"""

from __future__ import annotations

import time
from collections import deque
from collections.abc import Callable

from src.identidad.entities.ports.limite_de_recuperacion_port import LimiteDeRecuperacionPort
from src.settings import settings

_BARRIDO_CADA_SEGUNDOS = 60.0


class LimiteDeRecuperacionEnMemoria(LimiteDeRecuperacionPort):
    """Admite `max_por_correo` pedidos por correo y `max_por_origen` por origen en cada ventana."""

    def __init__(
        self,
        max_por_correo: int,
        max_por_origen: int,
        ventana_segundos: float,
        reloj: Callable[[], float] = time.monotonic,
    ) -> None:
        """Recibe los topes, la ventana y un reloj monótono (inyectable para los tests)."""
        self._max_por_correo = max_por_correo
        self._max_por_origen = max_por_origen
        self._ventana = ventana_segundos
        self._reloj = reloj
        self._por_correo: dict[str, deque[float]] = {}
        self._por_origen: dict[str, deque[float]] = {}
        self._ultimo_barrido = reloj()

    def admitir(self, correo: str, origen: str) -> bool:
        """Cuenta el pedido solo si pasan los dos topes."""
        ahora = self._reloj()
        self._barrer(ahora)
        clave = correo.strip().lower()
        del_correo = self._vigentes(self._por_correo, clave, ahora)
        del_origen = self._vigentes(self._por_origen, origen, ahora)
        if len(del_correo) >= self._max_por_correo or len(del_origen) >= self._max_por_origen:
            return False
        del_correo.append(ahora)
        del_origen.append(ahora)
        return True

    def _vigentes(
        self, registros: dict[str, deque[float]], clave: str, ahora: float
    ) -> deque[float]:
        """Los pedidos de `clave` dentro de la ventana; descarta los vencidos."""
        pedidos = registros.setdefault(clave, deque())
        while pedidos and ahora - pedidos[0] >= self._ventana:
            pedidos.popleft()
        return pedidos

    def _barrer(self, ahora: float) -> None:
        """Quita las claves sin pedidos vigentes, a lo sumo una vez por minuto."""
        if ahora - self._ultimo_barrido < _BARRIDO_CADA_SEGUNDOS:
            return
        self._ultimo_barrido = ahora
        for registros in (self._por_correo, self._por_origen):
            for clave in list(registros):
                pedidos = self._vigentes(registros, clave, ahora)
                if not pedidos:
                    del registros[clave]


_limite: LimiteDeRecuperacionEnMemoria | None = None


def obtener_limite_de_recuperacion() -> LimiteDeRecuperacionEnMemoria:
    """El límite del proceso, armado con la configuración la primera vez que se pide."""
    global _limite  # pylint: disable=global-statement
    if _limite is None:
        _limite = LimiteDeRecuperacionEnMemoria(
            settings.recuperacion_max_por_correo,
            settings.recuperacion_max_por_origen,
            settings.recuperacion_ventana_minutos * 60.0,
        )
    return _limite


def reiniciar_limite_de_recuperacion() -> None:
    """Descarta el límite del proceso (los tests)."""
    global _limite  # pylint: disable=global-statement
    _limite = None
