"""Puerto del reloj: la hora de un hecho se toma una sola vez y se pasa al dominio (`ADR-002`)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime


class Reloj(ABC):
    """Fuente de la hora actual."""

    @abstractmethod
    def ahora(self) -> datetime:
        """Devuelve el instante actual, con zona UTC."""
