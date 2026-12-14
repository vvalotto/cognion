"""Despachador de envíos: saca el correo del request y lo manda desde el mismo proceso (`US-RT-09`).

La aplicación es un solo proceso (`IM-05`), así que alcanza una tarea de `asyncio`: sin cola ni
infraestructura nueva. Lo que necesita la base queda dentro del request; acá solo entra la parte
SMTP, que no usa la sesión. Un envío que falla se registra y no se reintenta.
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable, Callable

from src.settings import settings

logger = logging.getLogger(__name__)

Envio = Callable[[], Awaitable[None]]


class DespachadorDeEnvios:
    """Entrega envíos a tareas del proceso con un tope de conexiones simultáneas."""

    def __init__(self, modo: str, concurrencia: int) -> None:
        """`modo` es `segundo_plano` o `inmediato` (espera el envío en el momento)."""
        self._inmediato = modo == "inmediato"
        self._concurrencia = concurrencia
        self._semaforo: asyncio.Semaphore | None = None
        self._pendientes: set[asyncio.Task[None]] = set()

    async def despachar(self, envio: Envio, descripcion: str) -> None:
        """Hace el envío fuera del request y vuelve; nunca lanza."""
        if self._inmediato:
            await self._ejecutar(envio, descripcion)
            return
        tarea = asyncio.create_task(self._ejecutar(envio, descripcion))
        self._pendientes.add(tarea)
        tarea.add_done_callback(self._pendientes.discard)

    async def esperar_pendientes(self, segundos: float) -> None:
        """Espera los envíos en curso; los que no terminan a tiempo se cancelan y se registran."""
        pendientes = set(self._pendientes)
        if not pendientes:
            return
        _, sin_terminar = await asyncio.wait(pendientes, timeout=segundos)
        for tarea in sin_terminar:
            tarea.cancel()
        if sin_terminar:
            logger.warning("Se cancelaron %d envíos que no terminaron al apagar", len(sin_terminar))
            await asyncio.gather(*sin_terminar, return_exceptions=True)

    async def _ejecutar(self, envio: Envio, descripcion: str) -> None:
        """Corre un envío respetando el tope de simultáneos; un fallo se registra y no sale."""
        if self._semaforo is None:
            self._semaforo = asyncio.Semaphore(self._concurrencia)
        try:
            async with self._semaforo:
                await envio()
        except asyncio.CancelledError:
            raise
        except Exception:  # pylint: disable=broad-except
            logger.warning("Fallo al enviar %s", descripcion, exc_info=True)


_despachador: DespachadorDeEnvios | None = None


def obtener_despachador() -> DespachadorDeEnvios:
    """El despachador del proceso, armado con la configuración la primera vez que se pide."""
    global _despachador  # pylint: disable=global-statement
    if _despachador is None:
        _despachador = DespachadorDeEnvios(settings.envio_modo, settings.envio_concurrencia)
    return _despachador


def reiniciar_despachador() -> None:
    """Descarta el despachador del proceso (los tests, que usan un loop por paso)."""
    global _despachador  # pylint: disable=global-statement
    _despachador = None
