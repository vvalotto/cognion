"""Controller de la API para la constancia en PDF de una evaluación finalizada (`US-MF-03`)."""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.interface_adapters.presenters.constancia_presenter import (
    ConstanciaSalida,
    presentar_constancia,
)
from src.actividad_evaluativa.use_cases.obtener_constancia_evaluacion import (
    ObtenerConstanciaEvaluacionUseCase,
)


class ConstanciaController:
    """Adapta el pedido HTTP al caso de uso de la constancia.

    Separado de `RevisionController` para no acercarlo a `max_cbo`: la revisión es una consulta de
    datos y la constancia, un documento.
    """

    def __init__(self, obtener_constancia: ObtenerConstanciaEvaluacionUseCase) -> None:
        """Recibe el caso de uso que arma y genera la constancia."""
        self._obtener_constancia = obtener_constancia

    async def obtener_constancia(
        self, evaluacion_id: UUID, estudiante_id: UUID
    ) -> ConstanciaSalida:
        """Devuelve el PDF de la evaluación del estudiante autenticado."""
        return presentar_constancia(
            await self._obtener_constancia.execute(evaluacion_id, estudiante_id)
        )
