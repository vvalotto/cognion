"""`US-12.3.2`: el reloj del sistema devuelve la hora en UTC."""

from __future__ import annotations

from datetime import UTC, datetime

from src.shared.frameworks.reloj import RelojDelSistema


def test_devuelve_la_hora_actual_en_utc() -> None:
    antes = datetime.now(UTC)
    ahora = RelojDelSistema().ahora()

    assert ahora.tzinfo is UTC
    assert antes <= ahora <= datetime.now(UTC)
