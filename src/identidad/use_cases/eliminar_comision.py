"""Caso de uso: baja de una comisión — física si nada la usa, lógica si algo la usa."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.comision import Comision
from src.identidad.entities.errors import ComisionNoExiste
from src.identidad.entities.ports.comision_query_port import ComisionQueryPort
from src.identidad.entities.ports.comision_repository_port import ComisionRepositoryPort
from src.identidad.entities.ports.evaluacion_consulta_port import EvaluacionConsultaPort
from src.identidad.entities.ports.uso_de_comision_port import UsoDeComisionPort


class EliminarComisionUseCase:
    """Da de baja una comisión: física si nada la usa, lógica (`activa=False`) si algo la usa."""

    def __init__(
        self,
        comision_repositorio: ComisionRepositoryPort,
        comision_query: ComisionQueryPort,
        evaluacion_consulta: EvaluacionConsultaPort,
        uso_de_comision: UsoDeComisionPort,
    ) -> None:
        """Recibe el repositorio de comisiones y los puertos de consulta de lo que la usa."""
        self._comision_repositorio = comision_repositorio
        self._comision_query = comision_query
        self._evaluacion_consulta = evaluacion_consulta
        self._uso_de_comision = uso_de_comision

    async def execute(self, comision_id: UUID) -> Comision | None:
        """Elimina o deshabilita `comision_id` según algo la use (`US-RT-05`).

        La usan sus estudiantes, las actividades o sesiones en vivo de Actividad Evaluativa y su
        trabajo práctico. Devuelve la `Comision` deshabilitada si se optó por baja
        lógica, o `None` si se eliminó físicamente. Lanza `ComisionNoExiste` si no existe.
        """
        comision = await self._comision_repositorio.obtener_por_id(comision_id)
        if comision is None:
            raise ComisionNoExiste(comision_id)

        if await self._la_usa_alguien(comision_id, comision.materia_id):
            comision.deshabilitar()
            await self._comision_repositorio.actualizar(comision)
            return comision

        await self._comision_repositorio.eliminar(comision_id)
        return None

    async def _la_usa_alguien(self, comision_id: UUID, materia_id: UUID) -> bool:
        """Si tiene inscripciones (aun de baja), actividades, sesiones o un trabajo práctico."""
        if await self._comision_query.tiene_inscripciones(comision_id):
            return True
        if await self._uso_de_comision.tiene_trabajo_practico(comision_id):
            return True
        return await self._evaluacion_consulta.comision_tiene_actividad(comision_id, materia_id)
