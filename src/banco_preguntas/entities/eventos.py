"""Eventos de dominio emitidos por el BC Banco de Preguntas."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID


def _ahora() -> datetime:
    """Devuelve el instante actual en UTC."""
    return datetime.now(UTC)


@dataclass(frozen=True)
class MateriaCreada:
    """Se dio de alta una materia nueva."""

    materia_id: UUID
    nombre: str
    ocurrido_en: datetime = field(default_factory=_ahora)


@dataclass(frozen=True)
class BancoCreado:
    """Se creó el banco de preguntas de una materia."""

    banco_id: UUID
    materia_id: UUID
    ocurrido_en: datetime = field(default_factory=_ahora)


@dataclass(frozen=True)
class PreguntaCargada:
    """Se cargó una pregunta nueva en un banco."""

    pregunta_id: UUID
    banco_id: UUID
    ocurrido_en: datetime = field(default_factory=_ahora)


@dataclass(frozen=True)
class PreguntaEditada:
    """Se editó una pregunta del banco: `pregunta_id` es la versión nueva (`US-RT-01`).

    `version_anterior_id` es la que quedó inactiva; es `None` si la edición no cambió nada.
    """

    pregunta_id: UUID
    banco_id: UUID
    version_anterior_id: UUID | None = None
    ocurrido_en: datetime = field(default_factory=_ahora)


@dataclass(frozen=True)
class PreguntaEliminada:
    """Se eliminó (baja lógica) una pregunta existente del banco."""

    pregunta_id: UUID
    banco_id: UUID
    ocurrido_en: datetime = field(default_factory=_ahora)
