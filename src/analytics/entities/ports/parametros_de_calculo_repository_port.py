"""Puerto del repositorio de parámetros de cálculo por comisión (`US-MF-04c`, `ADR-038`)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.analytics.entities.calculo.parametros import ParametrosDeCalculo


@dataclass(frozen=True)
class ParametrosGuardados:
    """Los parámetros que un docente dejó en una comisión, con quién y cuándo."""

    comision_id: UUID
    parametros: ParametrosDeCalculo
    actualizado_por: UUID
    actualizado_en: datetime


class ParametrosDeCalculoRepositoryPort(ABC):
    """Una fila por comisión; guardar reemplaza la anterior."""

    @abstractmethod
    async def obtener(self, comision_id: UUID) -> ParametrosDeCalculo | None:
        """Parámetros guardados de la comisión, o `None` si nunca se guardaron."""
        ...

    @abstractmethod
    async def guardar(self, guardados: ParametrosGuardados) -> None:
        """Guarda o reemplaza los parámetros de la comisión."""
        ...
