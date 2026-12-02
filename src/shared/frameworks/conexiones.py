"""Conexiones entre contextos que se resuelven al armar la aplicación (`ADR-033`, `US-12.4.3`).

Un contexto que necesita algo de otro que está *debajo* en el orden de dependencias no lo importa:
declara una `Conexion` en su `frameworks/` y quien arma la aplicación (`src/composicion/`) registra la
fábrica que la implementa. Usar una conexión sin haberla registrado da un error que la nombra.
"""

from __future__ import annotations

from collections.abc import Callable

from sqlalchemy.ext.asyncio import AsyncSession


class ConexionNoRegistrada(RuntimeError):
    """Se usó una conexión entre contextos que nadie registró."""


class Conexion[T]:
    """Lo que un contexto necesita de otro, resuelto con una fábrica registrada al armar la aplicación."""

    def __init__(self, nombre: str) -> None:
        """`nombre` dice qué es la conexión y quién la debe registrar; aparece en el error."""
        self._nombre = nombre
        self._fabrica: Callable[[AsyncSession], T] | None = None

    def registrar(self, fabrica: Callable[[AsyncSession], T]) -> None:
        """Registra la fábrica; una segunda llamada reemplaza a la anterior."""
        self._fabrica = fabrica

    def desregistrar(self) -> None:
        """Quita la fábrica (para los tests que prueban el error)."""
        self._fabrica = None

    def obtener(self, session: AsyncSession) -> T:
        """Arma la implementación sobre `session`, o levanta `ConexionNoRegistrada`."""
        if self._fabrica is None:
            raise ConexionNoRegistrada(
                f"Falta registrar la conexión «{self._nombre}»: llamá a "
                "`src.composicion.conectar_contextos()` al armar la aplicación."
            )
        return self._fabrica(session)
