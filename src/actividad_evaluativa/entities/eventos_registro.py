"""Único punto de traducción entre los eventos de dominio y el event store (`ADR-002`).

`para_almacenar` arma lo que se persiste; `desde_almacen` lo vuelve a convertir en un evento tipado
según su `event_type` y su versión de esquema. Cuando una forma cambie de manera incompatible, la
conversión de la forma vieja a la nueva va acá, al leer: un evento guardado nunca se reescribe.
"""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from src.actividad_evaluativa.entities import eventos, eventos_en_vivo
from src.actividad_evaluativa.entities.eventos_base import EventoDeDominio
from src.actividad_evaluativa.entities.ports.event_store_port import (
    VERSION_INICIAL,
    EventoAlmacenado,
    EventoParaAlmacenar,
)

_CLASES: dict[str, Any] = {
    clase.__name__: clase
    for clase in (
        eventos.ActividadEvaluativaCreada,
        eventos.ComisionesAsignadas,
        eventos.PeriodoDisponibilidadModificado,
        eventos.TituloActividadModificado,
        eventos.ActividadEvaluativaCerrada,
        eventos.ActividadEvaluativaEliminada,
        eventos.EvaluacionIniciada,
        eventos.RespuestaRegistrada,
        eventos.EvaluacionSuspendida,
        eventos.EvaluacionReanudada,
        eventos.EvaluacionFinalizada,
        eventos_en_vivo.SesionEnVivoCreada,
        eventos_en_vivo.EstudianteUnido,
        eventos_en_vivo.SesionEnVivoIniciada,
        eventos_en_vivo.SiguientePreguntaPresentada,
        eventos_en_vivo.OpcionesEnVivoMostradas,
        eventos_en_vivo.PreguntaEnVivoCerrada,
        eventos_en_vivo.SesionEnVivoFinalizada,
        eventos_en_vivo.SesionEnVivoCancelada,
        eventos_en_vivo.RespuestaEnVivoRegistrada,
        eventos_en_vivo.SesionEnVivoEliminada,
    )
}


class VersionDeEventoDesconocida(RuntimeError):
    """El stream tiene un evento con una versión de esquema que este código no sabe leer."""

    def __init__(self, event_type: str, schema_version: int) -> None:
        """Identifica el evento y la versión encontrada."""
        super().__init__(f"{event_type}: versión de esquema {schema_version} desconocida")


def para_almacenar(evento: EventoDeDominio) -> EventoParaAlmacenar:
    """Convierte un evento de dominio en lo que el event store persiste."""
    return EventoParaAlmacenar(
        event_type=type(evento).__name__,
        payload=evento.a_payload(),
        schema_version=VERSION_INICIAL,
        ocurrido_en=evento.instante,
    )


def desde_almacen(registro: EventoAlmacenado) -> EventoDeDominio | None:
    """Convierte un evento persistido en su tipo, o `None` si su `event_type` no tiene efecto."""
    clase = _CLASES.get(registro.event_type)
    if clase is None:
        return None
    if registro.schema_version != VERSION_INICIAL:
        raise VersionDeEventoDesconocida(registro.event_type, registro.schema_version)
    evento: EventoDeDominio = clase.desde_payload(registro.payload)
    return evento


def historia(registros: Iterable[EventoAlmacenado]) -> list[EventoDeDominio]:
    """Traduce un stream completo, en orden, para reconstruir su agregado."""
    return [evento for evento in map(desde_almacen, registros) if evento is not None]
