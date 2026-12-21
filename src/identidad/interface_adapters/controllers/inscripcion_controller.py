"""Controller de la inscripción por autoservicio del Estudiante (`US-13.2.2`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.interface_adapters.presenters.inscripcion_presenter import (
    ComisionesParaEstudianteSalida,
    InscripcionSalida,
    presentar_comisiones,
)
from src.identidad.use_cases.anotarse_en_comision import AnotarseEnComisionUseCase
from src.identidad.use_cases.listar_comisiones_para_estudiante import (
    ListarComisionesParaEstudianteUseCase,
)


class InscripcionController:
    """Adapta requests HTTP a consultar las comisiones y anotarse en una."""

    def __init__(
        self,
        listar: ListarComisionesParaEstudianteUseCase,
        anotarse: AnotarseEnComisionUseCase,
    ) -> None:
        """Recibe los dos casos de uso."""
        self._listar = listar
        self._anotarse = anotarse

    async def listar(self, estudiante_id: UUID) -> ComisionesParaEstudianteSalida:
        """Qué cursa y en qué se puede anotar."""
        return presentar_comisiones(await self._listar.execute(estudiante_id))

    async def anotarse(self, estudiante_id: UUID, comision_id: UUID) -> InscripcionSalida:
        """Anota al estudiante en la comisión."""
        return InscripcionSalida(await self._anotarse.execute(estudiante_id, comision_id))
