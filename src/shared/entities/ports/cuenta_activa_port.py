"""Puerto: si una cuenta sigue en condiciones de operar (`US-RT-08`, `ADR-013` enmendado)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID


class CuentaActivaPort(ABC):
    """Responde, por cada pedido autenticado, si la cuenta del token sigue activa."""

    @abstractmethod
    async def esta_activa(self, usuario_id: UUID) -> bool:
        """Dice si la cuenta existe y no está deshabilitada.

        Un bloqueo temporal por intentos fallidos no cuenta: solo impide un ingreso nuevo.
        """
