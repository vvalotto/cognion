"""Caso de uso: parámetros de cálculo vigentes de una comisión (`US-MF-04c`)."""

from __future__ import annotations

from uuid import UUID

from src.analytics.entities.calculo.parametros import ParametrosDeCalculo
from src.analytics.entities.ports.parametros_de_calculo_repository_port import (
    ParametrosDeCalculoRepositoryPort,
)
from src.analytics.use_cases._acceso_a_comision import AccesoAComision


async def parametros_vigentes(
    repositorio: ParametrosDeCalculoRepositoryPort, comision_id: UUID
) -> ParametrosDeCalculo:
    """Los guardados de la comisión, o los de la política si nunca se guardaron."""
    return await repositorio.obtener(comision_id) or ParametrosDeCalculo()


class ConsultarParametrosDeCalculoUseCase:
    """Entrega los parámetros vigentes, con la comisión abierta o cerrada."""

    def __init__(
        self, acceso: AccesoAComision, repositorio: ParametrosDeCalculoRepositoryPort
    ) -> None:
        """Recibe la verificación de acceso y el repositorio."""
        self._acceso = acceso
        self._repositorio = repositorio

    async def execute(self, comision_id: UUID, docente_id: UUID) -> ParametrosDeCalculo:
        """Parámetros de `comision_id`; 403 sin asignación, 404 si no existe."""
        await self._acceso.comision(docente_id, comision_id)
        return await parametros_vigentes(self._repositorio, comision_id)
