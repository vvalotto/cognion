"""Puerto de persistencia del agregado `Grupo`."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import UUID

from src.trabajos_practicos.entities.grupo import Grupo


@dataclass(frozen=True)
class LugarDelGrupo:
    """De qué trabajo y de qué comisión es un grupo."""

    trabajo_id: UUID
    comision_id: UUID


class GrupoRepositoryPort(ABC):
    """Guarda y recupera grupos enteros.

    No bloquea: quien modifica ya tiene bloqueado el trabajo práctico.
    """

    @abstractmethod
    async def guardar(self, grupo: Grupo) -> None:
        """Guarda el grupo, nuevo o modificado, y pasa sus `renglones` al historial.

        Levanta `YaTieneGrupo` si alguno ya figura en otro de la comisión.
        """

    @abstractmethod
    async def lugar_de(self, grupo_id: UUID) -> LugarDelGrupo | None:
        """De dónde es el grupo, o `None` si no existe."""

    @abstractmethod
    async def listar(self, lugar: LugarDelGrupo) -> list[Grupo]:
        """Los grupos de una comisión, por número."""

    @abstractmethod
    async def hay_evaluaciones_confirmadas(self, lugar: LugarDelGrupo) -> bool:
        """Si algún docente confirmó una evaluación de alguno de sus grupos (INV-TP-06)."""
