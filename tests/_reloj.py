"""Reloj de los tests: la hora del sistema, o un instante fijo si se indica."""

from __future__ import annotations

from datetime import UTC, datetime

from src.shared.entities.ports.reloj import Reloj


class RelojDePrueba(Reloj):
    """`Reloj` controlable desde un test."""

    def __init__(self, fijo: datetime | None = None) -> None:
        self.fijo = fijo

    def ahora(self) -> datetime:
        return self.fijo or datetime.now(UTC)
