"""Caso de uso: el docente o el administrador dan de baja a un inscripto (`US-13.3.1`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.ports.comision_repository_port import ComisionRepositoryPort
from src.identidad.entities.ports.evaluacion_consulta_port import EvaluacionConsultaPort
from src.identidad.use_cases._reglas_de_baja import exigir_baja_posible
from src.identidad.use_cases.autorizacion_comision import obtener_comision_accesible
from src.identidad.use_cases.dar_de_baja_inscripcion import DarDeBajaInscripcionUseCase


class DarDeBajaEstudianteUseCase:
    """Autoriza al que pide la baja, aplica las reglas y delega la baja en sí."""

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

    async def execute(
        self, comision_id: UUID, estudiante_id: UUID, por: UUID, docente_id: UUID | None
    ) -> None:
        """Da de baja la inscripción, con `por` como autor.

        `docente_id` es el docente que llama, que debe estar asignado; `None` es el
        administrador. Levanta `ComisionNoExiste`, `ComisionNoAutorizada`, `ComisionCerrada`/
        `ComisionDeshabilitada`, `TieneEvaluacionSinTerminar` e `InscripcionNoActiva`.
        """
        comision = await obtener_comision_accesible(self._comisiones, comision_id, docente_id)
        await exigir_baja_posible(comision, self._evaluaciones, estudiante_id, propia=False)
        await self._dar_de_baja.execute(estudiante_id, comision_id, por=por)
