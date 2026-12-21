"""Caso de uso: materia de la comisión del Estudiante autenticado."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from src.identidad.entities.errors import MateriaNoExiste, UsuarioNoExiste
from src.identidad.entities.ports.inscripcion_repository_port import InscripcionRepositoryPort
from src.identidad.entities.ports.materia_port import MateriaPort
from src.identidad.entities.ports.usuario_repository_port import UsuarioRepositoryPort
from src.identidad.entities.usuario import Estudiante


@dataclass(frozen=True)
class MateriaEstudianteResumen:
    """Materia de la comisión del Estudiante, con el nombre resuelto vía `MateriaPort`."""

    id: UUID
    nombre: str


class ListarMateriasDelEstudianteUseCase:
    """Resuelve las materias de las inscripciones activas del Estudiante (RF-11)."""

    def __init__(
        self,
        usuario_repositorio: UsuarioRepositoryPort,
        inscripciones: InscripcionRepositoryPort,
        materia_port: MateriaPort,
    ) -> None:
        """Recibe los repositorios de usuarios/comisiones y el puerto de materias a usar."""
        self._usuario_repositorio = usuario_repositorio
        self._inscripciones = inscripciones
        self._materia_port = materia_port

    async def execute(self, estudiante_id: UUID) -> list[MateriaEstudianteResumen]:
        """Devuelve las materias en las que el Estudiante tiene una inscripción activa.

        Lanza `UsuarioNoExiste`/`MateriaNoExiste` si alguna referencia resultara inválida. Un
        Estudiante sin inscripciones activas no tiene materias.
        """
        usuario = await self._usuario_repositorio.obtener_por_id(estudiante_id)
        if usuario is None:
            raise UsuarioNoExiste(estudiante_id)
        assert isinstance(usuario.perfil, Estudiante)

        resumenes = []
        for materia_id in await self._inscripciones.materias_activas(estudiante_id):
            materia = await self._materia_port.obtener(materia_id)
            if materia is None:
                raise MateriaNoExiste(materia_id)
            resumenes.append(MateriaEstudianteResumen(id=materia.id, nombre=materia.nombre))
        return resumenes
