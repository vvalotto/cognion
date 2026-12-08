"""Lo que todo evento de dominio de este contexto sabe hacer (`ADR-002`)."""

from __future__ import annotations

from dataclasses import dataclass, fields
from datetime import datetime
from typing import Any, Protocol, Self
from uuid import UUID

from src.actividad_evaluativa.entities.pregunta_asignada import PreguntaAsignada


def preguntas_a_payload(preguntas: list[PreguntaAsignada]) -> list[dict[str, Any]]:
    """Forma persistida del set de preguntas que fija un evento."""
    return [{"pregunta_id": str(p.pregunta_id), "orden": p.orden} for p in preguntas]


def preguntas_desde_payload(payload: list[dict[str, Any]]) -> list[PreguntaAsignada]:
    """Inverso de `preguntas_a_payload`."""
    return [PreguntaAsignada(UUID(p["pregunta_id"]), p["orden"]) for p in payload]


class EventoDeDominio(Protocol):
    """Un hecho ya ocurrido: sabe cuándo pasó y cuál es su forma persistida."""

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida del evento."""


@dataclass(frozen=True, kw_only=True)
class HechoSinDatos:
    """Un hecho del que solo importa sobre qué fue y cuándo.

    Cada subclase declara únicamente el `UUID` de aquello sobre lo que ocurrió.
    """

    ocurrido_en: datetime

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.ocurrido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida (versión 1): cada identificador como texto y la fecha en ISO 8601."""
        payload = {campo.name: str(getattr(self, campo.name)) for campo in fields(self)}
        payload["ocurrido_en"] = self.ocurrido_en.isoformat()
        return payload

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> Self:
        """Inverso de `a_payload`."""
        datos: dict[str, Any] = {
            campo.name: UUID(payload[campo.name])
            for campo in fields(cls)
            if campo.name != "ocurrido_en"
        }
        return cls(ocurrido_en=datetime.fromisoformat(payload["ocurrido_en"]), **datos)
