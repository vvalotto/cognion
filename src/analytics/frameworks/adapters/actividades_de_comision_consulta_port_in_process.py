"""Adapter de `ActividadesDeComisionConsultaPort` sobre el event store de Actividad Evaluativa."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.analytics.entities.ports.actividades_de_comision_consulta_port import (
    ActividadDeComision,
    ActividadesDeComisionConsultaPort,
)
from src.analytics.frameworks.adapters.evaluacion_desempeno_consulta_port_in_process import (
    actividades_visibles,
)


class ActividadesDeComisionConsultaPortInProcess(ActividadesDeComisionConsultaPort):
    """Deja las actividades de la materia visibles a la comisión."""

    def __init__(self, session: AsyncSession) -> None:
        """Recibe la sesión async compartida con el event store de Actividad Evaluativa."""
        self._session = session

    async def listar_actividades_de_comision(
        self, materia_id: UUID, comision_id: UUID, ahora: datetime
    ) -> list[ActividadDeComision]:
        """Ver `ActividadesDeComisionConsultaPort.listar_actividades_de_comision`."""
        return await actividades_visibles(self._session, materia_id, comision_id, ahora)
