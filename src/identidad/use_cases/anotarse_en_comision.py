"""Caso de uso: un estudiante se anota por su cuenta en una comisión (`US-13.2.2`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.errors import ComisionNoExiste, MateriaDeshabilitada
from src.identidad.entities.ports.comision_repository_port import ComisionRepositoryPort
from src.identidad.entities.ports.materia_port import MateriaPort
from src.identidad.use_cases.inscribir import InscribirUseCase


class AnotarseEnComisionUseCase:
    """Aplica las reglas propias del autoservicio y delega la inscripción en sí."""

    def __init__(
        self,
        comisiones: ComisionRepositoryPort,
        materias: MateriaPort,
        inscribir: InscribirUseCase,
    ) -> None:
        """Recibe comisiones, materias y el caso de uso de inscribir."""
        self._comisiones = comisiones
        self._materias = materias
        self._inscribir = inscribir

    async def execute(self, estudiante_id: UUID, comision_id: UUID) -> UUID:
        """Anota al estudiante y devuelve el id de la comisión.

        Además de lo que rechaza `InscribirUseCase`, levanta `MateriaDeshabilitada` si la materia
        está dada de baja y `ComisionSinDocente` si la comisión no tiene docente asignado.
        """
        comision = await self._comisiones.obtener_por_id(comision_id)
        if comision is None:
            raise ComisionNoExiste(comision_id)
        comision.exigir_admite_estudiantes()
        materia = await self._materias.obtener(comision.materia_id)
        if materia is None or not materia.activa:
            raise MateriaDeshabilitada(comision.materia_id)
        comision.exigir_tiene_docente()
        inscripcion = await self._inscribir.execute(estudiante_id, comision_id)
        return inscripcion.comision_id
