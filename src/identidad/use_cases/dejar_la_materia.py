"""Caso de uso: un estudiante deja por su cuenta una comisión que cursa (`US-13.2.3`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.errors import ComisionNoExiste
from src.identidad.entities.ports.comision_repository_port import ComisionRepositoryPort
from src.identidad.entities.ports.evaluacion_consulta_port import EvaluacionConsultaPort
from src.identidad.use_cases._reglas_de_baja import exigir_baja_posible
from src.identidad.use_cases.dar_de_baja_inscripcion import DarDeBajaInscripcionUseCase


class DejarLaMateriaUseCase:
    """Aplica las reglas propias del autoservicio y delega la baja en sí."""

    def __init__(
        self,
        comisiones: ComisionRepositoryPort,
        evaluaciones: EvaluacionConsultaPort,
        dar_de_baja: DarDeBajaInscripcionUseCase,
    ) -> None:
        """Recibe comisiones, la consulta de evaluaciones y el caso de uso de dar de baja."""
        self._comisiones = comisiones
        self._evaluaciones = evaluaciones
        self._dar_de_baja = dar_de_baja

    async def execute(self, estudiante_id: UUID, comision_id: UUID) -> None:
        """Da de baja la inscripción, con el propio estudiante como autor.

        Levanta `ComisionNoExiste`, `ComisionCerrada`/`ComisionDeshabilitada` si la cursada ya
        terminó, `TieneEvaluacionSinTerminar` si dejó una evaluación a medias e
        `InscripcionNoActiva` si no está anotado.
        """
        comision = await self._comisiones.obtener_por_id(comision_id)
        if comision is None:
            raise ComisionNoExiste(comision_id)
        await exigir_baja_posible(comision, self._evaluaciones, estudiante_id)
        await self._dar_de_baja.execute(estudiante_id, comision_id, por=estudiante_id)
