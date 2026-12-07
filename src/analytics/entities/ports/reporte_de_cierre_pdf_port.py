"""Puerto de generación del reporte PDF de cierre de una comisión (`US-MF-04b`, `ADR-037`)."""

from __future__ import annotations

from abc import ABC, abstractmethod

from src.analytics.entities.resultado_de_cierre import ResultadoDeCierre


class ReporteDeCierrePdfPort(ABC):
    """Dibuja la foto de un cierre en un PDF; no decide contenido ni toca la base."""

    @abstractmethod
    async def generar(self, resultado: ResultadoDeCierre, generado_en_local: str) -> bytes:
        """Bytes del PDF. `generado_en_local` es la hora de generación ya formateada (UTC-3)."""
        ...
