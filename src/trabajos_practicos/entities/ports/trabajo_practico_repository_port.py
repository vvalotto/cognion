"""Puerto de persistencia del agregado `TrabajoPractico`."""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from src.trabajos_practicos.entities.trabajo_practico import TrabajoPractico


class TrabajoPracticoRepositoryPort(ABC):
    """Guarda y recupera trabajos prácticos enteros."""

    @abstractmethod
    async def guardar(self, trabajo: TrabajoPractico) -> None:
        """Guarda el agregado, nuevo o modificado.

        Levanta `ComisionConTrabajo` si alguna de sus comisiones ya tiene otro trabajo (INV-TP-16).
        """

    @abstractmethod
    async def obtener(self, trabajo_id: UUID) -> TrabajoPractico | None:
        """Busca un trabajo por id, o `None` si no existe."""

    @abstractmethod
    async def obtener_para_modificar(
        self, trabajo_id: UUID, *, compartido: bool = False
    ) -> TrabajoPractico | None:
        """Como `obtener`, pero espera y bloquea a otro que lo esté modificando.

        Con `compartido` no cambia el trabajo, solo impide que otro lo cambie: varios que lo piden
        así no se esperan entre sí.
        """

    @abstractmethod
    async def obtener_de_la_comision(self, comision_id: UUID) -> TrabajoPractico | None:
        """El trabajo aplicado a la comisión, o `None` si no tiene."""

    @abstractmethod
    async def listar_de_la_materia(self, materia_id: UUID) -> list[TrabajoPractico]:
        """Los trabajos de la materia, del más reciente al más antiguo."""
