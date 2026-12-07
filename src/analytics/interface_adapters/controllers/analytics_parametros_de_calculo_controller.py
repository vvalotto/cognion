"""Controller de la API de Analytics: parámetros del cálculo y vista previa (`US-MF-04c`).

Separado del de resultado de cierre para no acercarse al umbral de acoplamiento (`max_cbo`).
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID

from src.analytics.entities.calculo.parametros import ParametrosDeCalculo
from src.analytics.interface_adapters.presenters.analytics_presenter import (
    ParametrosDeCalculoSalida,
    VistaPreviaSalida,
    presentar_parametros,
    presentar_vista_previa,
)
from src.analytics.use_cases.consultar_parametros_de_calculo import (
    ConsultarParametrosDeCalculoUseCase,
)
from src.analytics.use_cases.guardar_parametros_de_calculo import GuardarParametrosDeCalculoUseCase
from src.analytics.use_cases.prever_resultado_de_cierre import PreverResultadoDeCierreUseCase


@dataclass(frozen=True)
class ParametrosEntrada:
    """Parámetros tal como llegan en el request, todavía sin validar."""

    peso_evaluaciones: float
    no_realizada_cuenta_cero: bool

    def al_dominio(self) -> ParametrosDeCalculo:
        """Los valida al construir el valor del dominio."""
        return ParametrosDeCalculo(
            Decimal(str(self.peso_evaluaciones)), self.no_realizada_cuenta_cero
        )


class AnalyticsParametrosDeCalculoController:
    """Adapta los requests de parámetros y vista previa a sus casos de uso."""

    def __init__(
        self,
        consultar: ConsultarParametrosDeCalculoUseCase,
        guardar: GuardarParametrosDeCalculoUseCase,
        prever: PreverResultadoDeCierreUseCase,
    ) -> None:
        """Recibe los tres casos de uso."""
        self._consultar = consultar
        self._guardar = guardar
        self._prever = prever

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

    async def prever(
        self, comision_id: UUID, docente_id: UUID, entrada: ParametrosEntrada
    ) -> VistaPreviaSalida:
        """Resultado provisorio con los parámetros pedidos."""
        return presentar_vista_previa(
            await self._prever.execute(comision_id, docente_id, entrada.al_dominio())
        )
