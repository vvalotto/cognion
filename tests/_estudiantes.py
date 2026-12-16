"""Estudiantes con su inscripción, para armar escenarios de test (`US-13.1.1`)."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from src.identidad.entities.inscripcion import Inscripcion
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.repositories.inscripcion_repository import (
    SQLAlchemyInscripcionRepository,
)


def estudiante_en(nombre: str, email: str, password_hash: str, comision_id: UUID) -> Usuario:
    """Un estudiante nuevo cuya inscripción vigente es en `comision_id`; no persiste nada."""
    usuario = Usuario.crear_estudiante(nombre, email, password_hash)
    usuario.comision_vigente_id = comision_id
    return usuario


async def guardar_usuario(repositorio: Any, usuario: Usuario) -> None:
    """Guarda `usuario` y, si es un estudiante armado con `estudiante_en`, su inscripción.

    Contra un repositorio en memoria alcanza con guardar el usuario.
    """
    await repositorio.guardar(usuario)
    sesion = getattr(repositorio, "_session", None)
    if sesion is not None and usuario.comision_vigente_id is not None:
        await SQLAlchemyInscripcionRepository(sesion).guardar(
            Inscripcion(usuario.id, usuario.comision_vigente_id, usuario.creado_en)
        )
