"""Usuario y sus perfiles posibles dentro del BC Identidad."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

from src.identidad.entities.email import normalizar_email
from src.identidad.entities.errors import (
    PasswordDemasiadoCorta,
    PasswordDemasiadoLarga,
    PasswordSinComplejidadSuficiente,
)
from src.shared.entities.tipo_perfil import TipoPerfil

_LARGO_MINIMO_PASSWORD = 12
LARGO_MAXIMO_PASSWORD_BYTES = 72  # límite de bcrypt (`US-RT-04`)
_INTENTOS_MAXIMOS_CAMBIO_PASSWORD = 3
_INTENTOS_MAXIMOS_LOGIN = 3


def _ahora() -> datetime:
    """Devuelve el instante actual en UTC."""
    return datetime.now(UTC)


@dataclass(frozen=True)
class Administrador:
    """Perfil con permisos de administración de comisiones."""

    id: UUID


@dataclass(frozen=True)
class Docente:
    """Perfil asignable a comisiones para evaluar."""

    id: UUID


@dataclass(frozen=True)
class Estudiante:
    """Perfil que rinde evaluaciones, asignado a una comisión desde su creación (INV-ID-05)."""

    id: UUID
    comision_id: UUID


Perfil = Administrador | Docente | Estudiante


@dataclass
class Usuario:
    """Cuenta de una persona registrada en la plataforma."""

    id: UUID
    nombre: str
    email: str
    password_hash: str
    perfil: Perfil
    bloqueada: bool = False
    intentos_fallidos_login: int = 0
    intentos_fallidos_password: int = 0
    creado_en: datetime = field(default_factory=_ahora)
    deshabilitada: bool = False
    bloqueada_hasta: datetime | None = None

    @property
    def tipo_perfil(self) -> TipoPerfil:
        """Devuelve el `TipoPerfil` correspondiente al perfil concreto del usuario."""
        if isinstance(self.perfil, Administrador):
            return TipoPerfil.ADMINISTRADOR
        if isinstance(self.perfil, Docente):
            return TipoPerfil.DOCENTE
        return TipoPerfil.ESTUDIANTE

    @staticmethod
    def crear(nombre: str, email: str, password_hash: str, tipo_perfil: TipoPerfil) -> Usuario:
        """Crea un `Usuario` nuevo con perfil `Administrador` o `Docente`.

        `Estudiante` no se crea por esta vía porque requiere `comision_id` — usar
        `Usuario.crear_estudiante` (INV-ID-05, único camino: registro vía invitación).
        """
        if tipo_perfil is TipoPerfil.ESTUDIANTE:
            raise ValueError(
                "Estudiante no se crea con Usuario.crear() — usar Usuario.crear_estudiante()."
            )
        usuario_id = uuid4()
        perfil: Perfil = (
            Administrador(id=usuario_id)
            if tipo_perfil is TipoPerfil.ADMINISTRADOR
            else Docente(id=usuario_id)
        )
        return Usuario(
            id=usuario_id,
            nombre=nombre,
            email=normalizar_email(email),
            password_hash=password_hash,
            perfil=perfil,
        )

    @staticmethod
    def validar_password_nueva(password_nueva: str) -> None:
        """Valida INV-ID-11 (ampliada) sobre una contraseña en texto plano, antes de hashearla.

        Lanza `PasswordDemasiadoCorta` si no llega al mínimo de 12 caracteres.
        Lanza `PasswordDemasiadoLarga` si supera los 72 bytes (UTF-8) que admite el hash.
        Lanza `PasswordSinComplejidadSuficiente` si, cumpliendo la longitud, no mezcla al
        menos una mayúscula, un dígito y un símbolo no alfanumérico.
        """
        if len(password_nueva) < _LARGO_MINIMO_PASSWORD:
            raise PasswordDemasiadoCorta()
        if len(password_nueva.encode("utf-8")) > LARGO_MAXIMO_PASSWORD_BYTES:
            raise PasswordDemasiadoLarga()
        tiene_mayuscula = any(c.isupper() for c in password_nueva)
        tiene_digito = any(c.isdigit() for c in password_nueva)
        tiene_simbolo = any(not c.isalnum() for c in password_nueva)
        if not (tiene_mayuscula and tiene_digito and tiene_simbolo):
            raise PasswordSinComplejidadSuficiente()

    def editar_datos(self, nombre: str, email: str) -> None:
        """Corrige `nombre`/`email` de la cuenta (typos al darla de alta).

        No toca password, bloqueo ni perfil. La unicidad del email nuevo la valida el caso
        de uso, que sí tiene acceso al repositorio.
        """
        self.nombre = nombre
        self.email = normalizar_email(email)

    def deshabilitar(self) -> None:
        """Da de baja lógica la cuenta (tiene datos asociados, no se puede borrar).

        Distinto de `bloqueada` (automático, por intentos fallidos de login/cambio de
        contraseña) — `deshabilitada` es una decisión manual del Administrador, con su
        propio campo, y no se revierte con un reseteo de contraseña.
        """
        self.deshabilitada = True

    def activar(self) -> None:
        """Reactiva una cuenta previamente deshabilitada.

        No toca `bloqueada` ni los contadores de intentos fallidos — son un concepto
        separado que se resuelve con un reseteo de contraseña, no con esta acción.
        """
        self.deshabilitada = False

    def resetear_password(self, password_hash_nuevo: str) -> bool:
        """Fija `password_hash_nuevo` y desbloquea la cuenta si estaba bloqueada.

        Resetea `intentos_fallidos_login` e `intentos_fallidos_password` a 0 en ambos casos.
        Devuelve `True` si la cuenta estaba bloqueada antes del reseteo (el llamador decide si
        corresponde emitir `CuentaDesbloqueada`).
        """
        estaba_bloqueada = self.bloqueada
        self.password_hash = password_hash_nuevo
        self.bloqueada = False
        self.bloqueada_hasta = None
        self.intentos_fallidos_login = 0
        self.intentos_fallidos_password = 0
        return estaba_bloqueada

    def recuperar_password(self, password_hash_nuevo: str) -> bool:
        """Fija `password_hash_nuevo` tras un canje de token de recuperación (`US-ADJ-62`).

        Comportamiento idéntico a `resetear_password()`: quien canjeó el token demostró
        controlar la cuenta, así que también la desbloquea y resetea los contadores. No toca
        `deshabilitada` — recuperar la contraseña no reactiva una cuenta dada de baja.
        Devuelve `True` si la cuenta estaba bloqueada antes de la recuperación.
        """
        return self.resetear_password(password_hash_nuevo)

    def cambiar_password(self, password_hash_nuevo: str) -> None:
        """Fija `password_hash_nuevo` y resetea `intentos_fallidos_password` a 0.

        Se usa tras verificar la contraseña actual y validar la nueva (`US-2.2.5`) — no toca
        `bloqueada` ni `intentos_fallidos_login`, contadores independientes de este flujo.
        """
        self.password_hash = password_hash_nuevo
        self.intentos_fallidos_password = 0

    def registrar_fallo_login(self, conteo: int) -> bool:
        """Fija el total de intentos fallidos de ingreso que devolvió el almacenamiento (INV-ID-10).

        El total lo cuenta la base de forma atómica (`incrementar_intentos_login`): sumar acá sobre
        una lectura anterior perdía intentos con pedidos simultáneos (`IDE-DI-01`). Devuelve `True`
        si se alcanzó el umbral de bloqueo (3): el llamador resuelve la política con
        `bloquear_por_intentos_fallidos()`.
        """
        self.intentos_fallidos_login = conteo
        return conteo >= _INTENTOS_MAXIMOS_LOGIN

    def intentos_restantes_login(self) -> int:
        """Cantidad de fallos de ingreso que quedan antes del bloqueo automático (INV-ID-10)."""
        return max(0, _INTENTOS_MAXIMOS_LOGIN - self.intentos_fallidos_login)

    def registrar_fallo_cambio_password(self, conteo: int) -> bool:
        """Fija el total de intentos fallidos de cambio de la propia contraseña (INV-ID-10).

        Igual que `registrar_fallo_login`, con el total que devolvió
        `incrementar_intentos_password`. Devuelve `True` si se alcanzó el umbral (3 consecutivos).
        """
        self.intentos_fallidos_password = conteo
        return conteo >= _INTENTOS_MAXIMOS_CAMBIO_PASSWORD

    def intentos_restantes_cambio_password(self) -> int:
        """Cantidad de fallos que quedan antes del bloqueo automático (INV-ID-10)."""
        return max(0, _INTENTOS_MAXIMOS_CAMBIO_PASSWORD - self.intentos_fallidos_password)

    @staticmethod
    def crear_estudiante(nombre: str, email: str, password_hash: str, comision_id: UUID) -> Usuario:
        """Crea un `Usuario` nuevo con perfil `Estudiante` asignado a `comision_id` (INV-ID-05)."""
        usuario_id = uuid4()
        return Usuario(
            id=usuario_id,
            nombre=nombre,
            email=normalizar_email(email),
            password_hash=password_hash,
            perfil=Estudiante(id=usuario_id, comision_id=comision_id),
        )
