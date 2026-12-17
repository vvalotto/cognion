"""Caso de uso: inscribir a un estudiante en una comisión (`US-13.1.1`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.comision import Comision
from src.identidad.entities.errors import ComisionNoExiste, UsuarioNoExiste, YaCursaLaMateria
from src.identidad.entities.inscripcion import Inscripcion
from src.identidad.entities.ports.comision_repository_port import ComisionRepositoryPort
from src.identidad.entities.ports.inscripcion_repository_port import InscripcionRepositoryPort
from src.shared.entities.ports.reloj import Reloj


class InscribirUseCase:
    """Anota a un estudiante en una comisión abierta, con una sola comisión abierta por materia."""

    def __init__(
        self,
        comisiones: ComisionRepositoryPort,
        inscripciones: InscripcionRepositoryPort,
        reloj: Reloj,
    ) -> None:
        """Recibe los repositorios de comisiones e inscripciones y el reloj."""
        self._comisiones = comisiones
        self._inscripciones = inscripciones
        self._reloj = reloj

    async def execute(self, estudiante_id: UUID, comision_id: UUID) -> Inscripcion:
        """Crea la inscripción, o reactiva la que el estudiante había dejado.

        Lanza `ComisionNoExiste`, `ComisionCerrada`/`ComisionDeshabilitada` si la comisión no admite
        estudiantes, `UsuarioNoExiste` si no hay tal estudiante y `YaCursaLaMateria` si ya tiene una
        inscripción activa en una comisión abierta de esa materia.
        """
        comision = await self._comision_que_admite(comision_id)
        if not await self._inscripciones.bloquear_estudiante(estudiante_id):
            raise UsuarioNoExiste(estudiante_id)
        if await self._inscripciones.comision_que_cursa(estudiante_id, comision.materia_id):
            raise YaCursaLaMateria(comision.materia_id)

        inscripcion = await self._inscripciones.obtener(estudiante_id, comision_id)
        if inscripcion is None:
            inscripcion = Inscripcion(estudiante_id, comision_id, self._reloj.ahora())
        else:
            inscripcion.reactivar(self._reloj.ahora())
        await self._inscripciones.guardar(inscripcion)
        return inscripcion

    async def _comision_que_admite(self, comision_id: UUID) -> Comision:
        """La comisión, si existe y admite estudiantes."""
        comision = await self._comisiones.obtener_por_id(comision_id)
        if comision is None:
            raise ComisionNoExiste(comision_id)
        comision.exigir_admite_estudiantes()
        return comision
