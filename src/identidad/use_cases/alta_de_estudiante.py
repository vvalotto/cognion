"""Alta de la cuenta de un estudiante junto con su primera inscripción (`US-13.1.1`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.inscripcion import Inscripcion
from src.identidad.entities.ports.inscripcion_repository_port import InscripcionRepositoryPort
from src.identidad.entities.ports.usuario_repository_port import UsuarioRepositoryPort
from src.identidad.entities.usuario import Usuario


class AltaDeEstudiante:
    """Guarda un estudiante nuevo y su inscripción, en la misma unidad de trabajo.

    Lo usa el registro por invitación; las validaciones previas (correo, contraseña, comisión que
    admite estudiantes) son suyas. El autoregistro no inscribe (`US-13.2.1`).
    """

    def __init__(
        self, usuarios: UsuarioRepositoryPort, inscripciones: InscripcionRepositoryPort
    ) -> None:
        """Recibe los repositorios de usuarios y de inscripciones."""
        self._usuarios = usuarios
        self._inscripciones = inscripciones

    async def guardar(self, usuario: Usuario, comision_id: UUID) -> None:
        """Guarda el estudiante `usuario` con una inscripción activa en `comision_id`."""
        await self._usuarios.guardar(usuario)
        await self._inscripciones.guardar(Inscripcion(usuario.id, comision_id, usuario.creado_en))
