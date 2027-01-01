"""Controller de los trabajos prácticos del estudiante."""

from __future__ import annotations

from uuid import UUID

from src.trabajos_practicos.interface_adapters.presenters.mis_trabajos_presenter import (
    MiTrabajoEnListaSalida,
    MiTrabajoSalida,
    presentar_en_lista,
    presentar_mi_trabajo,
)
from src.trabajos_practicos.use_cases.detalle_de_trabajo import DetalleDeTrabajoService
from src.trabajos_practicos.use_cases.mis_trabajos import (
    ListarMisTrabajosUseCase,
    VerMiTrabajoUseCase,
)


class MisTrabajosController:
    """Los trabajos que cursa un estudiante y sus notas."""

    def __init__(
        self,
        listar: ListarMisTrabajosUseCase,
        ver: VerMiTrabajoUseCase,
        detalle: DetalleDeTrabajoService,
    ) -> None:
        """Recibe los casos de uso y el servicio que nombra la materia y la comisión."""
        self._listar = listar
        self._ver = ver
        self._detalle = detalle

    async def listar(self, estudiante_id: UUID) -> list[MiTrabajoEnListaSalida]:
        """Los de sus comisiones."""
        return [
            presentar_en_lista(await self._detalle.armar(cursado.trabajo), cursado.comision_id)
            for cursado in await self._listar.execute(estudiante_id)
        ]

    async def ver(self, estudiante_id: UUID, trabajo_id: UUID) -> MiTrabajoSalida:
        """Uno, con sus notas."""
        notas = await self._ver.execute(estudiante_id, trabajo_id)
        return presentar_mi_trabajo(notas, await self._detalle.armar(notas.cursado.trabajo))
