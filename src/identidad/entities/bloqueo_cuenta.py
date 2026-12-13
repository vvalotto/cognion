"""Política de bloqueo de cuentas por intentos fallidos (INV-ID-10, INV-ID-20, INV-ID-21).

Funciones de dominio puras sobre `Usuario`, fuera de la entidad para que esta no crezca con cada
regla de ciclo de vida de la cuenta.
"""

from __future__ import annotations

from datetime import datetime, timedelta

from src.identidad.entities.usuario import Administrador, Usuario

INTENTOS_MAXIMOS_LOGIN = 3


def registrar_fallo_login(usuario: Usuario, conteo: int) -> bool:
    """Fija el total de intentos fallidos de ingreso que devolvió el almacenamiento (INV-ID-10).

    El total lo cuenta la base de forma atómica (`incrementar_intentos_login`): sumar sobre una
    lectura anterior perdía intentos con pedidos simultáneos (`IDE-DI-01`). Devuelve `True` si se
    alcanzó el umbral de bloqueo; el llamador resuelve entonces la política con
    `bloquear_por_intentos_fallidos`.
    """
    usuario.intentos_fallidos_login = conteo
    return conteo >= INTENTOS_MAXIMOS_LOGIN


def intentos_restantes_login(usuario: Usuario) -> int:
    """Cantidad de fallos de ingreso que quedan antes del bloqueo automático (INV-ID-10)."""
    return max(0, INTENTOS_MAXIMOS_LOGIN - usuario.intentos_fallidos_login)


def es_administrador_operativo(usuario: Usuario) -> bool:
    """Indica si es un Administrador que puede operar: ni deshabilitado ni bloqueado."""
    return (
        isinstance(usuario.perfil, Administrador)
        and not usuario.deshabilitada
        and not usuario.bloqueada
    )


def bloquear_por_intentos_fallidos(
    usuario: Usuario, es_ultimo_administrador: bool, ahora: datetime, duracion: timedelta
) -> None:
    """Bloquea la cuenta tras el 3er fallo consecutivo (INV-ID-10, INV-ID-21).

    El último Administrador operativo queda bloqueado solo hasta `ahora + duracion`, para que el
    sistema no quede sin quien lo opere; cualquier otra cuenta, de forma permanente.
    """
    usuario.bloqueada = True
    usuario.bloqueada_hasta = ahora + duracion if es_ultimo_administrador else None


def tiene_bloqueo_temporal_vigente(usuario: Usuario, ahora: datetime) -> bool:
    """Indica si está bloqueada con un bloqueo temporal que todavía no venció."""
    return (
        usuario.bloqueada
        and usuario.bloqueada_hasta is not None
        and ahora < usuario.bloqueada_hasta
    )


def levantar_bloqueo_si_vencio(usuario: Usuario, ahora: datetime) -> bool:
    """Levanta un bloqueo temporal ya vencido, reseteando los contadores (vencimiento perezoso).

    Devuelve `True` si levantó el bloqueo. No toca un bloqueo permanente ni uno vigente.
    """
    hasta = usuario.bloqueada_hasta
    if not usuario.bloqueada or hasta is None or ahora < hasta:
        return False
    usuario.bloqueada = False
    usuario.bloqueada_hasta = None
    usuario.intentos_fallidos_login = 0
    usuario.intentos_fallidos_password = 0
    return True
