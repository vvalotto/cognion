"""Controller de la API de Analytics: parámetros del cálculo de una comisión (`US-MF-04c`).

La vista previa, que es una consulta de resultados, la atiende `AnalyticsResultadoCierreController`.
"""

from __future__ import annotations

from uuid import UUID

from src.analytics.interface_adapters.controllers.parametros_entrada import ParametrosEntrada
from src.analytics.interface_adapters.presenters.analytics_presenter import (
    ParametrosDeCalculoSalida,
    presentar_parametros,
)
from src.analytics.use_cases.consultar_parametros_de_calculo import (
    ConsultarParametrosDeCalculoUseCase,
)
from src.analytics.use_cases.guardar_parametros_de_calculo import GuardarParametrosDeCalculoUseCase


class AnalyticsParametrosDeCalculoController:
    """Adapta los requests de consulta y guardado de parámetros a sus casos de uso."""

    def __init__(
        self,
        consultar: ConsultarParametrosDeCalculoUseCase,
        guardar: GuardarParametrosDeCalculoUseCase,
    ) -> None:
        """Recibe los dos casos de uso."""
        self._consultar = consultar
        self._guardar = guardar

    async def consultar(self, comision_id: UUID, docente_id: UUID) -> ParametrosDeCalculoSalida:
        """Parámetros vigentes de la comisión."""
        return presentar_parametros(await self._consultar.execute(comision_id, docente_id))

    async def guardar(
        self, comision_id: UUID, docente_id: UUID, entrada: ParametrosEntrada
    ) -> ParametrosDeCalculoSalida:
        """Guarda los parámetros y devuelve los que quedaron."""
        return presentar_parametros(
            await self._guardar.execute(comision_id, docente_id, entrada.al_dominio())
        )
