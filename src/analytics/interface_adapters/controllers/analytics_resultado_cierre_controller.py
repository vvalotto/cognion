"""Controller de la API de Analytics: resultado final y reporte de una comisión cerrada (`US-MF-04b`).

Cuarto controller del BC, separado de los otros por responsabilidad y para no acercarse al umbral de
acoplamiento (`max_cbo`): mismo criterio que `AnalyticsCompletitudController`.
"""

from __future__ import annotations

from uuid import UUID

from src.analytics.interface_adapters.presenters.analytics_presenter import (
    ResultadoDeCierreSalida,
    presentar_resultado_de_cierre,
)
from src.analytics.use_cases.generar_reporte_de_cierre import (
    GenerarReporteDeCierreUseCase,
    ReporteDeCierre,
)
from src.analytics.use_cases.obtener_resultado_de_cierre import ObtenerResultadoDeCierreUseCase


class AnalyticsResultadoCierreController:
    """Adapta los requests de resultado final y de reporte PDF a sus casos de uso."""

    def __init__(
        self,
        obtener_resultado: ObtenerResultadoDeCierreUseCase,
        generar_reporte: GenerarReporteDeCierreUseCase,
    ) -> None:
        """Recibe los dos casos de uso de este controller."""
        self._obtener_resultado = obtener_resultado
        self._generar_reporte = generar_reporte

    async def obtener_resultado(
        self, comision_id: UUID, docente_id: UUID
    ) -> ResultadoDeCierreSalida:
        """Foto del resultado final de la comisión cerrada."""
        resultado = await self._obtener_resultado.execute(comision_id, docente_id)
        return presentar_resultado_de_cierre(resultado)

    async def generar_reporte(self, comision_id: UUID, docente_id: UUID) -> ReporteDeCierre:
        """PDF del resultado final de la comisión cerrada."""
        return await self._generar_reporte.execute(comision_id, docente_id)
