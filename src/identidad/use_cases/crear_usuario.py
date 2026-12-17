"""Caso de uso: alta de un usuario nuevo."""

from __future__ import annotations

from src.identidad.entities.errors import EmailYaRegistrado
from src.identidad.entities.eventos import UsuarioCreado
from src.identidad.entities.ports.password_hasher_port import PasswordHasherPort
from src.identidad.entities.ports.usuario_repository_port import UsuarioRepositoryPort
from src.identidad.entities.usuario import Usuario
from src.shared.entities.tipo_perfil import TipoPerfil


class CrearUsuarioUseCase:
    """Registra un usuario nuevo validando que el email no esté en uso."""

    def __init__(self, repositorio: UsuarioRepositoryPort, hasher: PasswordHasherPort) -> None:
        """Recibe el repositorio de usuarios y el hasher de contraseñas a usar."""
        self._repositorio = repositorio
        self._hasher = hasher

    async def execute(
        self, nombre: str, email: str, password: str, tipo_perfil: TipoPerfil
    ) -> tuple[Usuario, UsuarioCreado]:
        """Crea y persiste el usuario, y devuelve el usuario junto al evento emitido.

        Lanza `EmailYaRegistrado` si el email ya está en uso, o `PasswordDemasiadoCorta`/
        `PasswordSinComplejidadSuficiente` si `password` no cumple INV-ID-11 (`US-ADJ-36`).
        """
        if await self._repositorio.existe_email(email):
            raise EmailYaRegistrado(email)

        Usuario.validar_password_nueva(password)
        password_hash = await self._hasher.hash_async(password)
        if tipo_perfil is TipoPerfil.ESTUDIANTE:
            usuario = Usuario.crear_estudiante(nombre, email, password_hash)
        else:
            usuario = Usuario.crear(nombre, email, password_hash, tipo_perfil)
        await self._repositorio.guardar(usuario)

        evento = UsuarioCreado(
            usuario_id=usuario.id, email=usuario.email, tipo_perfil=usuario.tipo_perfil.value
        )
        return usuario, evento
