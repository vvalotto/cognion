"""Puerto del repositorio de fotos del resultado final (`US-MF-04b`, `ADR-038`)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from uuid import UUID

from src.analytics.entities.resultado_de_cierre import ResultadoDeCierre


class ResultadoDeCierreRepositoryPort(ABC):
    """Guarda y recupera la foto de un cierre; nunca la modifica."""

    @abstractmethod
    async def obtener(self, comision_id: UUID, cerrada_en: datetime) -> ResultadoDeCierre | None:
        """Foto de ese cierre, o `None` si todavía no se tomó."""
        ...

    @abstractmethod
    async def guardar(self, resultado: ResultadoDeCierre) -> ResultadoDeCierre:
        """Guarda la foto si no existe la de ese cierre y devuelve la que quedó guardada.

        Con dos pedidos simultáneos queda una sola: el que pierde recibe la ganadora.
        """
        ...
