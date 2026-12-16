"""Caso de uso: registro de un Estudiante vía invitación."""

from __future__ import annotations

from datetime import UTC, datetime

from src.identidad.entities.errors import (
    ComisionNoExiste,
    EmailYaRegistrado,
    InvitacionInvalida,
)
from src.identidad.entities.eventos import InvitacionAceptada, UsuarioRegistrado
from src.identidad.entities.invitacion import Invitacion
from src.identidad.entities.ports.comision_repository_port import ComisionRepositoryPort
from src.identidad.entities.ports.invitacion_repository_port import InvitacionRepositoryPort
from src.identidad.entities.ports.password_hasher_port import PasswordHasherPort
from src.identidad.entities.ports.usuario_repository_port import UsuarioRepositoryPort
from src.identidad.entities.usuario import Usuario
from src.identidad.use_cases.alta_de_estudiante import AltaDeEstudiante


class RegistrarEstudianteUseCase:
    """Registra un Estudiante que acepta una invitación vigente y lo asigna a su comisión."""

    def __init__(
        self,
        invitacion_repositorio: InvitacionRepositoryPort,
        usuario_repositorio: UsuarioRepositoryPort,
        hasher: PasswordHasherPort,
        comision_repositorio: ComisionRepositoryPort,
        alta: AltaDeEstudiante,
    ) -> None:
        """Recibe los repositorios y el hasher a usar."""
        self._invitacion_repositorio = invitacion_repositorio
        self._usuario_repositorio = usuario_repositorio
        self._hasher = hasher
        self._comision_repositorio = comision_repositorio
        self._alta = alta

    async def execute(
        self, token: str, nombre: str, email: str, password: str
    ) -> tuple[Usuario, InvitacionAceptada, UsuarioRegistrado]:
        """Crea el Usuario con perfil Estudiante y consume la invitación en la misma operación.

        Lanza `InvitacionInvalida`, `InvitacionVencida`, `InvitacionRevocada` o `InvitacionYaUsada`
        si la invitación no sirve (INV-ID-01, INV-ID-03; la grupal admite varios usos, `US-ADJ-67`),
        `ComisionCerrada`/`ComisionDeshabilitada` si su comisión ya no admite estudiantes
        (`US-RT-05`), `EmailYaRegistrado` (INV-ID-04) o `PasswordDemasiadoCorta`/
        `PasswordSinComplejidadSuficiente` (INV-ID-11). Un registro rechazado no gasta la
        invitación.
        """
        invitacion = await self._buscar_invitacion_que_admite(token)

        if await self._usuario_repositorio.existe_email(email):
            raise EmailYaRegistrado(email)

        Usuario.validar_password_nueva(password)
        password_hash = await self._hasher.hash_async(password)
        usuario = Usuario.crear_estudiante(nombre, email, password_hash)
        await self._alta.guardar(usuario, invitacion.comision_id)

        invitacion.aceptar(datetime.now(UTC))
        if invitacion.grupal:
            # Varios registros llegan a la vez: el contador se suma en la base, no se reescribe.
            await self._invitacion_repositorio.incrementar_usos(invitacion.id)
        else:
            await self._invitacion_repositorio.actualizar(invitacion)

        evento_invitacion = InvitacionAceptada(
            invitacion_id=invitacion.id, comision_id=invitacion.comision_id, usuario_id=usuario.id
        )
        evento_usuario = UsuarioRegistrado(
            usuario_id=usuario.id, email=usuario.email, comision_id=invitacion.comision_id
        )
        return usuario, evento_invitacion, evento_usuario

    async def _buscar_invitacion_que_admite(self, token: str) -> Invitacion:
        """Busca la invitación por token y valida que siga vigente y que su comisión admita.

        Lanza `InvitacionInvalida` si el token no corresponde a ninguna invitación; delega en
        `Invitacion.verificar_vigente` la distinción entre vencida, revocada y ya usada, y en
        `Comision.exigir_admite_estudiantes` el rechazo por comisión cerrada o dada de baja
        (`US-RT-05`). No consume la invitación.
        """
        invitacion = await self._invitacion_repositorio.obtener_por_token(token)
        if invitacion is None:
            raise InvitacionInvalida(token)
        if not invitacion.grupal:
            # La individual se bloquea hasta terminar: con registros simultáneos, el segundo espera
            # y la relee ya usada (`IDE-DI-02`). La grupal no: admite varios a la vez.
            invitacion = await self._invitacion_repositorio.obtener_individual_bloqueada(
                invitacion.id
            )
            if invitacion is None:
                raise InvitacionInvalida(token)
        invitacion.verificar_vigente(datetime.now(UTC))
        comision = await self._comision_repositorio.obtener_por_id(invitacion.comision_id)
        if comision is None:
            raise ComisionNoExiste(invitacion.comision_id)
        comision.exigir_admite_estudiantes()
        return invitacion
