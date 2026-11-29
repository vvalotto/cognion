"""Aggregate `ParticipacionEnVivo` (`BC-actividad-evaluativa-modelo.md` §14)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any
from uuid import UUID, uuid5

from src.actividad_evaluativa.entities.errors import RespuestaYaRegistrada
from src.actividad_evaluativa.entities.eventos_base import EventoDeDominio
from src.actividad_evaluativa.entities.eventos_en_vivo import (
    EstudianteUnido,
    RespuestaEnVivoRegistrada,
)

_NAMESPACE_PARTICIPACION = UUID("5b7e0c1a-93d4-4f6e-a2b8-1c4d6e8f0a3b")


@dataclass(frozen=True)
class RespuestaEnVivo:
    """Respuesta de un Estudiante a una pregunta de la sesión en vivo — inmutable (§14).

    `contenido` tiene el mismo shape que `Respuesta.contenido` (`{opcion_indice}` o `{valor}`);
    `tiempo_respuesta_segundos` lo mide el servidor, nunca el cliente.
    """

    pregunta_id: UUID
    contenido: dict[str, Any]
    es_correcta: bool
    tiempo_respuesta_segundos: float
    puntaje: int


@dataclass
class ParticipacionEnVivo:
    """Participación de un Estudiante en una sesión en vivo — un aggregate por par.

    `id` determinístico (`id_para`) — el stream del event store se indexa por ese id, que sirve
    a la vez de mecanismo de idempotencia (INV-AEV-06): dos `UnirseASesionEnVivo` del mismo par
    resuelven al mismo stream. `respuestas` guarda una `RespuestaEnVivo` por pregunta (INV-AEV-07).
    """

    id: UUID
    sesion_id: UUID
    estudiante_id: UUID
    unido_en: datetime
    respuestas: list[RespuestaEnVivo] = field(default_factory=list)

    @staticmethod
    def id_para(sesion_id: UUID, estudiante_id: UUID) -> UUID:
        """Deriva el id determinístico del par `(sesion_id, estudiante_id)` (INV-AEV-06)."""
        return uuid5(_NAMESPACE_PARTICIPACION, f"{sesion_id}:{estudiante_id}")

    @staticmethod
    def unirse(
        sesion_id: UUID, estudiante_id: UUID, ahora: datetime
    ) -> tuple[ParticipacionEnVivo, EstudianteUnido]:
        """Crea la participación de `estudiante_id` en `sesion_id` y emite `EstudianteUnido`.

        Sin validación propia: que la sesión exista y no esté `Finalizada`, y la idempotencia
        (no crear una segunda), son responsabilidad del Use Case, que necesita el event store.
        """
        evento = EstudianteUnido(sesion_id=sesion_id, estudiante_id=estudiante_id, unido_en=ahora)
        return _desde_union(evento), evento

    @property
    def puntaje_acumulado(self) -> int:
        """Suma el puntaje de todas las respuestas de la participación."""
        return sum(respuesta.puntaje for respuesta in self.respuestas)

    def validar_para_responder(self, pregunta_id: UUID) -> None:
        """Rechaza con `RespuestaYaRegistrada` si ya respondió `pregunta_id` (INV-AEV-07)."""
        if any(respuesta.pregunta_id == pregunta_id for respuesta in self.respuestas):
            raise RespuestaYaRegistrada(self.sesion_id, pregunta_id)

    def responder(
        self,
        pregunta_id: UUID,
        contenido: dict[str, Any],
        es_correcta: bool,
        tiempo_respuesta_segundos: float,
        puntaje: int,
        ahora: datetime,
    ) -> RespuestaEnVivoRegistrada:
        """Registra la respuesta a `pregunta_id` — un solo intento por pregunta (INV-AEV-07)."""
        self.validar_para_responder(pregunta_id)
        evento = RespuestaEnVivoRegistrada(
            sesion_id=self.sesion_id,
            estudiante_id=self.estudiante_id,
            pregunta_id=pregunta_id,
            contenido=contenido,
            es_correcta=es_correcta,
            tiempo_respuesta_segundos=tiempo_respuesta_segundos,
            puntaje=puntaje,
            ocurrido_en=ahora,
        )
        _aplicar_evento(self, evento)
        return evento

    @staticmethod
    def reconstruir(eventos: list[EventoDeDominio]) -> ParticipacionEnVivo:
        """Reconstruye la participación reproduciendo su stream (replay, `ADR-002`).

        El primer evento es `EstudianteUnido`; los siguientes se aplican con la misma función que
        usa `responder` al emitirlos.
        """
        primero = eventos[0]
        assert isinstance(primero, EstudianteUnido)
        participacion = _desde_union(primero)
        for evento in eventos[1:]:
            _aplicar_evento(participacion, evento)
        return participacion


def _desde_union(evento: EstudianteUnido) -> ParticipacionEnVivo:
    """Estado inicial que fija el primer evento del stream."""
    return ParticipacionEnVivo(
        id=ParticipacionEnVivo.id_para(evento.sesion_id, evento.estudiante_id),
        sesion_id=evento.sesion_id,
        estudiante_id=evento.estudiante_id,
        unido_en=evento.unido_en,
    )


def _aplicar_evento(participacion: ParticipacionEnVivo, evento: EventoDeDominio) -> None:
    """Cambia el estado según el evento: la usan `responder` y `reconstruir`."""
    if isinstance(evento, RespuestaEnVivoRegistrada):
        participacion.respuestas.append(
            RespuestaEnVivo(
                pregunta_id=evento.pregunta_id,
                contenido=evento.contenido,
                es_correcta=evento.es_correcta,
                tiempo_respuesta_segundos=evento.tiempo_respuesta_segundos,
                puntaje=evento.puntaje,
            )
        )
