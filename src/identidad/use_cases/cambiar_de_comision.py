"""Caso de uso: un estudiante se pasa a otra comisión de una materia que cursa (`US-13.2.3`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.errors import (
    InscripcionNoActiva,
    NoCursaLaMateria,
    TieneEvaluacionSinTerminar,
    UsuarioNoExiste,
    YaCursaLaMateria,
)
from src.identidad.entities.inscripcion import Inscripcion
from src.identidad.entities.ports.comision_repository_port import ComisionRepositoryPort
from src.identidad.entities.ports.evaluacion_consulta_port import EvaluacionConsultaPort
from src.identidad.entities.ports.inscripcion_repository_port import InscripcionRepositoryPort
from src.identidad.entities.ports.materia_port import MateriaPort
from src.identidad.use_cases._comision_ofrecida import comision_ofrecida
from src.shared.entities.ports.reloj import Reloj


class CambiarDeComisionUseCase:
    """Da la baja en la comisión de origen y el alta en la de destino, en un solo paso.

    La unidad de trabajo confirma también ante un error de dominio (`ADR-028`): todas las
    validaciones van antes de la primera escritura, para que un rechazo no deje al estudiante
    sin ninguna comisión.
    """

    def __init__(
        self,
        comisiones: ComisionRepositoryPort,
        materias: MateriaPort,
        inscripciones: InscripcionRepositoryPort,
        evaluaciones: EvaluacionConsultaPort,
        reloj: Reloj,
    ) -> None:
        """Recibe comisiones, materias, inscripciones, la consulta de evaluaciones y el reloj."""
        self._comisiones = comisiones
        self._materias = materias
        self._inscripciones = inscripciones
        self._evaluaciones = evaluaciones
        self._reloj = reloj

    async def execute(
        self, estudiante_id: UUID, comision_id: UUID, por: UUID | None = None
    ) -> UUID:
        """Cambia al estudiante a `comision_id` y devuelve ese id.

        `por` es quien hace el cambio; sin él, el propio estudiante.

        Levanta lo que levanta `comision_ofrecida` si el destino no se ofrece, `NoCursaLaMateria`
        si no cursa esa materia, `YaCursaLaMateria` si ya está en el destino y
        `TieneEvaluacionSinTerminar` si dejó una evaluación a medias en la comisión de origen.
        """
        destino = await comision_ofrecida(self._comisiones, self._materias, comision_id)
        origen = await self._origen(estudiante_id, destino.materia_id, comision_id)
        sin_terminar = await self._evaluaciones.titulos_sin_terminar(
            estudiante_id, origen.comision_id, destino.materia_id
        )
        if sin_terminar:
            raise TieneEvaluacionSinTerminar(origen.comision_id, sin_terminar, propia=por is None)

        ahora = self._reloj.ahora()
        alta = await self._inscripciones.obtener(estudiante_id, comision_id)
        if alta is None:
            alta = Inscripcion(estudiante_id, comision_id, ahora)
        else:
            alta.reactivar(ahora)
        origen.dar_de_baja(por or estudiante_id, ahora)
        await self._inscripciones.guardar(origen)
        await self._inscripciones.guardar(alta)
        return comision_id

    async def _origen(self, estudiante_id: UUID, materia_id: UUID, destino_id: UUID) -> Inscripcion:
        """La inscripción que se va a dejar, leída con el estudiante ya bloqueado."""
        if not await self._inscripciones.bloquear_estudiante(estudiante_id):
            raise UsuarioNoExiste(estudiante_id)
        origen_id = await self._inscripciones.comision_que_cursa(estudiante_id, materia_id)
        if origen_id is None:
            raise NoCursaLaMateria(materia_id)
        if origen_id == destino_id:
            raise YaCursaLaMateria(materia_id)
        origen = await self._inscripciones.obtener(estudiante_id, origen_id)
        if origen is None:
            raise InscripcionNoActiva(origen_id)
        return origen
