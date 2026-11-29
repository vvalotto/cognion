"""Implementación del puerto `Reloj` sobre el reloj del sistema."""

from __future__ import annotations

from datetime import UTC, datetime

from src.shared.entities.ports.reloj import Reloj


class RelojDelSistema(Reloj):
    """`Reloj` que lee la hora del sistema operativo."""

    def ahora(self) -> datetime:
        """Devuelve el instante actual en UTC."""
        return datetime.now(UTC)
