"""Caso de uso: guardar los parámetros de cálculo de una comisión abierta (`US-MF-04c`)."""

from __future__ import annotations

from uuid import UUID

from src.analytics.entities.calculo.parametros import ParametrosDeCalculo
from src.analytics.entities.ports.parametros_de_calculo_repository_port import (
    ParametrosDeCalculoRepositoryPort,
    ParametrosGuardados,
)
from src.analytics.use_cases._acceso_a_comision import AccesoAComision, exigir_abierta
from src.shared.entities.ports.reloj import Reloj


class GuardarParametrosDeCalculoUseCase:
    """Deja en la comisión los parámetros que usará su cierre."""

    def __init__(
        self,
        acceso: AccesoAComision,
        repositorio: ParametrosDeCalculoRepositoryPort,
        reloj: Reloj,
    ) -> None:
        """Recibe la verificación de acceso, el repositorio y el reloj."""
        self._acceso = acceso
        self._repositorio = repositorio
        self._reloj = reloj

    async def execute(
        self, comision_id: UUID, docente_id: UUID, parametros: ParametrosDeCalculo
    ) -> ParametrosDeCalculo:
        """Guarda `parametros`; 403 sin asignación, 404 si no existe, 409 si está cerrada."""
        exigir_abierta(await self._acceso.comision(docente_id, comision_id))
        await self._repositorio.guardar(
            ParametrosGuardados(comision_id, parametros, docente_id, self._reloj.ahora())
        )
        return parametros
