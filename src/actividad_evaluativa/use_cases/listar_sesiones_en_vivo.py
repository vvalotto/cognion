"""Caso de uso: listar las sesiones en vivo de una Comisión (US-6.3.2)."""

from __future__ import annotations

from dataclasses import replace
from uuid import UUID

from src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo import EstadoSesionEnVivo
from src.actividad_evaluativa.entities.errors import ComisionNoAutorizada, ComisionRequerida
from src.actividad_evaluativa.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.actividad_evaluativa.entities.ports.estudiante_consulta_port import (
    EstudianteConsultaPort,
)
from src.actividad_evaluativa.entities.ports.materia_consulta_port import MateriaConsultaPort
from src.actividad_evaluativa.entities.ports.sesiones_en_vivo_query_port import (
    SesionEnVivoResumen,
    SesionesEnVivoQueryPort,
)
from src.actividad_evaluativa.use_cases._autorizacion_docente import exigir_docente_de_comision
from src.shared.entities.tipo_perfil import TipoPerfil


class ListarSesionesEnVivoUseCase:
    """Resuelve la Comisión efectiva según el rol y enriquece cada sesión con `materia_nombre`."""

    def __init__(
        self,
        estudiante_consulta: EstudianteConsultaPort,
        sesiones_query: SesionesEnVivoQueryPort,
        materia_consulta: MateriaConsultaPort,
        comision_consulta: ComisionConsultaPort,
    ) -> None:
        """Recibe las consultas de Identidad, de sesiones y de Banco de Preguntas."""
        self._estudiante_consulta = estudiante_consulta
        self._sesiones_query = sesiones_query
        self._materia_consulta = materia_consulta
        self._comision_consulta = comision_consulta

    async def execute(
        self,
        usuario_id: UUID,
        rol: TipoPerfil,
        comision_id: UUID | None,
        estados: list[EstadoSesionEnVivo],
    ) -> list[SesionEnVivoResumen]:
        """Devuelve las sesiones visibles para `usuario_id` según su rol.

        Levanta `ComisionRequerida` (Docente sin `comision_id`) o `ComisionNoAutorizada`
        (Estudiante pidiendo una Comisión que no es la propia, o Docente no asignado a la que
        pide, `US-RT-08`).
        """
        sesiones: list[SesionEnVivoResumen] = []
        for comision in await self._comisiones_efectivas(usuario_id, rol, comision_id):
            sesiones += await self._sesiones_query.listar(comision, estados)
        sesiones.sort(key=lambda sesion: sesion.creada_en, reverse=True)
        return await self._con_nombre_de_materia(sesiones)

    async def _comisiones_efectivas(
        self, usuario_id: UUID, rol: TipoPerfil, comision_id: UUID | None
    ) -> list[UUID]:
        """Devuelve las Comisiones a consultar; ninguna si el Estudiante no cursa nada."""
        if rol is TipoPerfil.ESTUDIANTE:
            propias = (
                await self._estudiante_consulta.inscripciones(usuario_id)
            ).comisiones_activas()
            if comision_id is None:
                return propias
            if comision_id not in propias:
                raise ComisionNoAutorizada(comision_id)
            return [comision_id]
        if comision_id is None:
            raise ComisionRequerida()
        await exigir_docente_de_comision(self._comision_consulta, usuario_id, comision_id)
        return [comision_id]

    async def _con_nombre_de_materia(
        self, sesiones: list[SesionEnVivoResumen]
    ) -> list[SesionEnVivoResumen]:
        """Resuelve `materia_nombre` por cada `materia_id` único (una sola consulta por lote)."""
        nombres: dict[UUID, str] = {}
        for materia_id in {sesion.materia_id for sesion in sesiones}:
            materia = await self._materia_consulta.obtener(materia_id)
            nombres[materia_id] = materia.nombre if materia is not None else ""
        return [replace(s, materia_nombre=nombres[s.materia_id]) for s in sesiones]
