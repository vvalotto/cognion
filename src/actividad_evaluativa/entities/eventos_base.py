"""Lo que todo evento de dominio de este contexto sabe hacer (`ADR-002`)."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Protocol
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
