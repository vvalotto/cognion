"""`hora_argentina`: hora local fija UTC-3 para los documentos (`ADR-037`)."""

from __future__ import annotations

from datetime import UTC, datetime

from src.shared.entities.hora_argentina import SIN_DATO, hora_argentina


def test_convierte_de_utc_a_hora_argentina() -> None:
    assert hora_argentina(datetime(2026, 12, 7, 13, 15, tzinfo=UTC)) == "07/12/2026 10:15"


def test_un_instante_sin_zona_se_toma_como_utc() -> None:
    assert hora_argentina(datetime(2026, 12, 7, 1, 0)) == "06/12/2026 22:00"


def test_sin_instante_devuelve_guion() -> None:
    assert hora_argentina(None) == SIN_DATO
