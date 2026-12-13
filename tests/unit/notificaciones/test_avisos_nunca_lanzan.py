"""`US-RT-06`: aunque falle la base al resolver destinatarios, `publico` no propaga."""

from __future__ import annotations

from datetime import UTC, datetime
from uuid import uuid4

import pytest

from src.notificaciones.publico import AvisosDeNotificaciones

pytestmark = pytest.mark.historia("US-RT-06")


class _SesionRota:
    """Una sesión de base de datos cuyas consultas fallan."""

    async def execute(self, *args, **kwargs):
        raise ConnectionError("base no disponible")

    async def get(self, *args, **kwargs):
        raise ConnectionError("base no disponible")


async def test_los_tres_avisos_resisten_una_base_caida():
    avisos = AvisosDeNotificaciones(_SesionRota())  # type: ignore[arg-type]
    actividad, materia, comisiones = uuid4(), uuid4(), [uuid4()]
    ahora = datetime.now(UTC)

    await avisos.avisar_apertura(actividad, materia, "M", "T", ahora, ahora, comisiones)
    await avisos.avisar_cierre(actividad, materia, "M", "T", comisiones)
    await avisos.avisar_eliminacion(actividad, materia, "M", "T", comisiones)
