"""Configuración común de la suite: aborta antes de vaciar una base que no sea descartable (VT-03)."""

import os
from pathlib import Path

import pytest

from tests.guarda_base import verificar_base_descartable

# `ADR-018` (enmendado, `US-12.2.5`): los tests corren cada paso en su propio event loop y no pueden reutilizar
# conexiones; piden `NullPool`. Va antes de que cualquier módulo importe `src.settings`.
os.environ["DB_POOL"] = "nula"
# `US-RT-09`: en la suite el correo se envía en el momento (determinista); el despachador real se prueba aparte.
os.environ["ENVIO_MODO"] = "inmediato"

_CARPETAS_QUE_USAN_LA_BASE = ("integration", "step_defs", "uat")
_RAIZ_TESTS = Path(__file__).resolve().parent


def _usa_la_base(item: pytest.Item) -> bool:
    relativa = Path(str(item.path)).resolve().relative_to(_RAIZ_TESTS)
    return relativa.parts[0] in _CARPETAS_QUE_USAN_LA_BASE


def pytest_collection_finish(session: pytest.Session) -> None:
    """Si la corrida incluye tests que vacían la base, verifica que `DATABASE_URL` sea de prueba."""
    if any(_usa_la_base(item) for item in session.items):
        from src.settings import settings

        try:
            verificar_base_descartable(settings.database_url)
        except RuntimeError as error:
            raise pytest.UsageError(str(error)) from error


@pytest.fixture(scope="session", autouse=True)
def contextos_conectados() -> None:
    """Registra las conexiones entre contextos, como hace `src/app.py` al armarse (`US-12.4.3`)."""
    from src.composicion import conectar_contextos

    conectar_contextos()


@pytest.fixture(autouse=True)
def cuentas_activas_por_defecto() -> None:
    """Todo token vale salvo en los tests que piden `cuentas_reales()` (`US-RT-08`)."""
    from tests._cuentas_de_prueba import todas_activas

    todas_activas()


@pytest.fixture(autouse=True)
def actividades_con_comision(
    monkeypatch: pytest.MonkeyPatch, request: pytest.FixtureRequest
) -> None:
    """Los tests de la API anteriores a `US-RT-02` crean actividades sin comisión: se les completa.

    Solo actúa en los tests que usan la base y cuando el cuerpo no trae `comisiones_ids`.
    """
    partes = Path(str(request.node.path)).resolve().relative_to(_RAIZ_TESTS).parts
    if partes[0] not in _CARPETAS_QUE_USAN_LA_BASE:
        return
    import httpx

    from tests._comisiones_de_actividad import parchear_post

    monkeypatch.setattr(httpx.AsyncClient, "post", parchear_post(httpx.AsyncClient.post))


@pytest.fixture(autouse=True)
def envio_y_limite_reiniciados() -> None:
    """Cada test arranca con un despachador y un límite de recuperación nuevos (`US-RT-09`)."""
    from src.identidad.frameworks.limite_de_recuperacion_en_memoria import (
        reiniciar_limite_de_recuperacion,
    )
    from src.shared.frameworks.despachador_de_envios import reiniciar_despachador

    reiniciar_despachador()
    reiniciar_limite_de_recuperacion()
