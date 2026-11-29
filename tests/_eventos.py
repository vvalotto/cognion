"""Completa las siembras mínimas de eventos: la lectura es estricta (`US-12.3.2`, D3).

Un test que solo quiere dejar un stream en cierto estado indica lo que le importa; el resto toma valores
cualquiera con la forma persistida correcta.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any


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
    } | (payload or {})
