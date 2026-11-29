"""Completa las siembras mínimas de eventos: la lectura es estricta (`US-12.3.2`, D3).

Un test que solo quiere dejar un stream en cierto estado indica lo que le importa; el resto toma valores
cualquiera con la forma persistida correcta.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

from src.actividad_evaluativa.entities.ports.event_store_port import EventoParaAlmacenar


def completo(payload: dict[str, Any] | None = None) -> dict[str, Any]:
    ahora = datetime.now(UTC).isoformat()
    return {
        "sesion_id": str(uuid.uuid4()),
        "ocurrido_en": ahora,
        "unido_en": ahora,
        "pregunta_actual_indice": 0,
        "pregunta_id": str(uuid.uuid4()),
        "pregunta": {
            "pregunta_id": str(uuid.uuid4()),
            "enunciado": "¿?",
            "tipo": "verdadero_falso",
        },
        "opciones": None,
        "evaluacion_id": str(uuid.uuid4()),
        "actividad_id": str(uuid.uuid4()),
        "estudiante_id": str(uuid.uuid4()),
        "materia_id": str(uuid.uuid4()),
        "comision_id": str(uuid.uuid4()),
        "respuesta_id": str(uuid.uuid4()),
        "actor": "estudiante",
        "preguntas": [],
        "preguntas_asignadas": [],
        "tiempo_limite_por_pregunta_segundos": 30,
        "fecha_apertura": ahora,
        "fecha_cierre": ahora,
        "nueva_fecha_cierre": ahora,
        "nuevo_titulo": "",
        "cantidad_preguntas": 1,
        "cantidad_intentos_permitidos": 1,
        "numero_intento": 1,
        "contenido": {"valor": True},
        "es_correcta": True,
        "tiempo_respuesta_segundos": 1.0,
        "puntaje": 0,
    } | (payload or {})


def evento_completo(event_type: str, payload: dict[str, Any] | None = None) -> EventoParaAlmacenar:
    """`EventoParaAlmacenar` con el payload completado."""
    return EventoParaAlmacenar(event_type=event_type, payload=completo(payload))
