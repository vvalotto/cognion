"""Correo de una cuenta: se guarda recortado y en minúsculas, con formato válido (`US-RT-04`, INV-ID-04)."""

from __future__ import annotations

import re

from src.identidad.entities.errors import EmailInvalido

LARGO_MAXIMO_EMAIL = 255
_FORMATO = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s.]+$")


def normalizar_email(email: str) -> str:
    """Devuelve `email` recortado y en minúsculas; lanza `EmailInvalido` si no tiene formato de correo.

    Dos escrituras que solo difieren en mayúsculas son el mismo correo (`IDE-DI-07`).
    """
    normalizado = email.strip().lower()
    if len(normalizado) > LARGO_MAXIMO_EMAIL or not _FORMATO.match(normalizado):
        raise EmailInvalido()
    return normalizado
