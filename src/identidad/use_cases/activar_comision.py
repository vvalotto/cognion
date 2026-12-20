"""Caso de uso: reactivar una comisión previamente deshabilitada."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.comision import Comision
from src.identidad.entities.errors import ComisionNoExiste
from src.identidad.entities.ports.comision_repository_port import ComisionRepositoryPort
from src.identidad.entities.ports.conflicto_de_apertura_port import ConflictoDeAperturaPort
from src.identidad.use_cases._conflicto_de_apertura import exigir_sin_estudiantes_en_otra


class ActivarComisionUseCase:
    """Reactiva una comisión deshabilitada, volviéndola a mostrar en los listados normales."""

    def __init__(
        self,
        comision_repositorio: ComisionRepositoryPort,
        conflictos: ConflictoDeAperturaPort,
    ) -> None:
        """Recibe el repositorio de comisiones y el control de inscriptos en otra comisión."""
        self._comision_repositorio = comision_repositorio
        self._conflictos = conflictos

    async def execute(self, comision_id: UUID) -> Comision:
        """Activa `comision_id`.

        Lanza `ComisionNoExiste`, o `ComisionConEstudiantesEnOtra` si vuelve a quedar abierta y
        algún inscripto cursa la materia en otra. Si está cerrada, el control llega al reabrirla.
        """
        comision = await self._comision_repositorio.obtener_por_id(comision_id)
        if comision is None:
            raise ComisionNoExiste(comision_id)

        if not comision.activa and not comision.cerrada:
            await exigir_sin_estudiantes_en_otra(self._conflictos, comision)
        comision.activar()
        await self._comision_repositorio.actualizar(comision)
        return comision
