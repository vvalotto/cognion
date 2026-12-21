"""Caso de uso: dar de baja la inscripción de un estudiante en una comisión (`US-13.1.1`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.errors import InscripcionNoActiva
from src.identidad.entities.inscripcion import Inscripcion
from src.identidad.entities.ports.inscripcion_repository_port import InscripcionRepositoryPort
from src.shared.entities.ports.reloj import Reloj


class DarDeBajaInscripcionUseCase:
    """Deja `de_baja` una inscripción activa, sin borrarla."""

    def __init__(self, inscripciones: InscripcionRepositoryPort, reloj: Reloj) -> None:
        """Recibe el repositorio de inscripciones y el reloj."""
        self._inscripciones = inscripciones
        self._reloj = reloj

    async def execute(self, estudiante_id: UUID, comision_id: UUID, por: UUID) -> Inscripcion:
        """Da de baja la inscripción del par y registra quién lo hizo.

        Lanza `InscripcionNoActiva` si no existe o ya estaba dada de baja.
        """
        await self._inscripciones.bloquear_estudiante(estudiante_id)
        inscripcion = await self._inscripciones.obtener(estudiante_id, comision_id)
        if inscripcion is None:
            raise InscripcionNoActiva(comision_id)
        inscripcion.dar_de_baja(por, self._reloj.ahora())
        await self._inscripciones.guardar(inscripcion)
        return inscripcion
