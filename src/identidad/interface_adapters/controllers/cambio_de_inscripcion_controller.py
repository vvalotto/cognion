"""Controller de dejar la materia y cambiar de comisión (`US-13.2.3`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.interface_adapters.presenters.inscripcion_presenter import InscripcionSalida
from src.identidad.use_cases.cambiar_de_comision import CambiarDeComisionUseCase
from src.identidad.use_cases.dejar_la_materia import DejarLaMateriaUseCase


class CambioDeInscripcionController:
    """Adapta requests HTTP a dejar una comisión o pasarse a otra."""

    def __init__(self, dejar: DejarLaMateriaUseCase, cambiar: CambiarDeComisionUseCase) -> None:
        """Recibe los dos casos de uso."""
        self._dejar = dejar
        self._cambiar = cambiar

    async def dejar(self, estudiante_id: UUID, comision_id: UUID) -> None:
        """Da de baja al estudiante en la comisión."""
        await self._dejar.execute(estudiante_id, comision_id)

    async def cambiar(self, estudiante_id: UUID, comision_id: UUID) -> InscripcionSalida:
        """Pasa al estudiante a la comisión de destino."""
        return InscripcionSalida(await self._cambiar.execute(estudiante_id, comision_id))
