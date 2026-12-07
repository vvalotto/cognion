"""Hora de Argentina para los documentos (`ADR-037`).

UTC-3 sin horario de verano, con un desplazamiento fijo, para no depender de la base de zonas
horarias del sistema.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta, timezone

HUSO_ARGENTINA = timezone(timedelta(hours=-3))
SIN_DATO = "—"


def hora_argentina(instante: datetime | None) -> str:
    """Formatea un instante como `dd/mm/aaaa hh:mm` en hora de Argentina; `—` si no hay."""
    if instante is None:
        return SIN_DATO
    if instante.tzinfo is None:
        instante = instante.replace(tzinfo=UTC)
    return instante.astimezone(HUSO_ARGENTINA).strftime("%d/%m/%Y %H:%M")
