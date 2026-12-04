"""Armado compartido del mensaje `pregunta_presentada` (`US-6.1.4`, `US-6.2.6`)."""

from __future__ import annotations

from typing import Any

from src.actividad_evaluativa.entities.eventos_en_vivo import (
    SesionEnVivoIniciada,
    SiguientePreguntaPresentada,
)

EventoPreguntaPresentada = SesionEnVivoIniciada | SiguientePreguntaPresentada


def mensaje_pregunta_presentada(evento: EventoPreguntaPresentada) -> dict[str, Any]:
    """Arma el mensaje de broadcast: solo el enunciado de la pregunta actual, sin opciones (§16)."""
    return {
        "tipo": "pregunta_presentada",
        "pregunta_actual_indice": evento.pregunta_actual_indice,
        "pregunta": {
            "pregunta_id": str(evento.pregunta_id),
            "enunciado": evento.enunciado,
            "tipo": evento.tipo,
        },
    }
