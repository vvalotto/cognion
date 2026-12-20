"""La cuenta sobre la que el administrador gestiona inscripciones (`US-13.3.2`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.errors import CuentaInactiva, UsuarioNoExiste
from src.identidad.entities.ports.usuario_repository_port import UsuarioRepositoryPort
from src.identidad.entities.usuario import Usuario
from src.shared.entities.tipo_perfil import TipoPerfil


async def cuenta_de_estudiante(usuarios: UsuarioRepositoryPort, usuario_id: UUID) -> Usuario:
    """La cuenta, si existe y es de un estudiante; si no, `UsuarioNoExiste`."""
    usuario = await usuarios.obtener_por_id(usuario_id)
    if usuario is None or usuario.tipo_perfil != TipoPerfil.ESTUDIANTE:
        raise UsuarioNoExiste(usuario_id)
    return usuario


async def exigir_estudiante_activo(usuarios: UsuarioRepositoryPort, usuario_id: UUID) -> None:
    """Además de ser de un estudiante, la cuenta no puede estar dada de baja."""
    if (await cuenta_de_estudiante(usuarios, usuario_id)).deshabilitada:
        raise CuentaInactiva(usuario_id)
