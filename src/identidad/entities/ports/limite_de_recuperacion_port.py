"""Puerto del límite de pedidos de recuperación de contraseña, dueño de Identidad (`US-RT-09`)."""

from __future__ import annotations

from abc import ABC, abstractmethod


class LimiteDeRecuperacionPort(ABC):
    """Decide si un pedido de recuperación se atiende o se descarta sin avisar."""

    @abstractmethod
    def admitir(self, correo: str, origen: str) -> bool:
        """Devuelve si el pedido entra y, solo en ese caso, lo cuenta contra los dos topes.

        Un pedido rechazado no consume cupo. El `correo` se cuenta exista o no la cuenta.
        """
