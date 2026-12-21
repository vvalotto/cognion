"""Controller de la baja de un inscripto por el docente o el administrador (`US-13.3.1`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.use_cases.dar_de_baja_estudiante import DarDeBajaEstudianteUseCase


class BajaDeEstudianteController:
    """Adapta el request HTTP a dar de baja a un estudiante de una comisión."""

    def __init__(self, dar_de_baja: DarDeBajaEstudianteUseCase) -> None:
        """Recibe el caso de uso."""
        self._dar_de_baja = dar_de_baja

    async def dar_de_baja(
        self, comision_id: UUID, estudiante_id: UUID, por: UUID, docente_id: UUID | None
    ) -> None:
        """Da de baja al estudiante en la comisión, a pedido de `por`."""
        await self._dar_de_baja.execute(comision_id, estudiante_id, por, docente_id)
