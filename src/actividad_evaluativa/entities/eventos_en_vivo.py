"""Eventos de dominio del modo en vivo del BC Actividad Evaluativa (`US-6.1.2` en adelante)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any
from uuid import UUID

from src.actividad_evaluativa.entities.eventos_base import (
    preguntas_a_payload,
    preguntas_desde_payload,
)
from src.actividad_evaluativa.entities.pregunta_asignada import PreguntaAsignada

if TYPE_CHECKING:
    from src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo import (
        ActividadEvaluativaEnVivo,
    )
    from src.actividad_evaluativa.entities.participacion_en_vivo import (
        ParticipacionEnVivo,
        RespuestaEnVivo,
    )


def _ahora() -> datetime:
    """Devuelve el instante actual en UTC."""
    return datetime.now(UTC)


@dataclass(frozen=True)
class SesionEnVivoCreada:
    """Se dio de alta una `ActividadEvaluativaEnVivo` — primer evento de su stream."""

    sesion_id: UUID
    comision_id: UUID
    materia_id: UUID
    preguntas: list[PreguntaAsignada]
    tiempo_limite_por_pregunta_segundos: int
    unidad_tematica: str | None = None
    tema: str | None = None
    ocurrido_en: datetime = field(default_factory=_ahora)

    @classmethod
    def desde_sesion(cls, sesion: ActividadEvaluativaEnVivo) -> SesionEnVivoCreada:
        """Construye el evento a partir de una sesión recién creada.

        El evento es quien conoce sus campos: el caso de uso (`CrearSesionEnVivoUseCase`) solo delega,
        igual que `ActividadEvaluativaCreada.desde_actividad`.
        """
        return cls(
            sesion_id=sesion.id,
            comision_id=sesion.comision_id,
            materia_id=sesion.materia_id,
            preguntas=sesion.preguntas,
            tiempo_limite_por_pregunta_segundos=sesion.tiempo_limite_por_pregunta_segundos,
            unidad_tematica=sesion.unidad_tematica,
            tema=sesion.tema,
        )

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.ocurrido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida del evento (versión 1)."""
        return {
            "sesion_id": str(self.sesion_id),
            "comision_id": str(self.comision_id),
            "materia_id": str(self.materia_id),
            "preguntas": preguntas_a_payload(self.preguntas),
            "tiempo_limite_por_pregunta_segundos": self.tiempo_limite_por_pregunta_segundos,
            "unidad_tematica": self.unidad_tematica,
            "tema": self.tema,
            "ocurrido_en": self.ocurrido_en.isoformat(),
        }

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> SesionEnVivoCreada:
        """Inverso de `a_payload`."""
        return cls(
            sesion_id=UUID(payload["sesion_id"]),
            comision_id=UUID(payload["comision_id"]),
            materia_id=UUID(payload["materia_id"]),
            preguntas=preguntas_desde_payload(payload["preguntas"]),
            tiempo_limite_por_pregunta_segundos=int(payload["tiempo_limite_por_pregunta_segundos"]),
            unidad_tematica=payload.get("unidad_tematica") or None,
            tema=payload.get("tema") or None,
            ocurrido_en=datetime.fromisoformat(payload["ocurrido_en"]),
        )


@dataclass(frozen=True)
class EstudianteUnido:
    """Un Estudiante se unió a una sesión en vivo — primer evento de su `ParticipacionEnVivo`."""

    sesion_id: UUID
    estudiante_id: UUID
    unido_en: datetime = field(default_factory=_ahora)

    @classmethod
    def desde_participacion(cls, participacion: ParticipacionEnVivo) -> EstudianteUnido:
        """Construye el evento a partir de una `ParticipacionEnVivo` recién creada."""
        return cls(
            sesion_id=participacion.sesion_id,
            estudiante_id=participacion.estudiante_id,
            unido_en=participacion.unido_en,
        )

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.unido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida del evento (versión 1)."""
        return {
            "sesion_id": str(self.sesion_id),
            "estudiante_id": str(self.estudiante_id),
            "unido_en": self.unido_en.isoformat(),
        }

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> EstudianteUnido:
        """Inverso de `a_payload`."""
        return cls(
            sesion_id=UUID(payload["sesion_id"]),
            estudiante_id=UUID(payload["estudiante_id"]),
            unido_en=datetime.fromisoformat(payload["unido_en"]),
        )


@dataclass(frozen=True)
class SesionEnVivoIniciada:
    """El Docente inició la sesión — se presenta el enunciado de la primera pregunta.

    Segundo evento del stream de la sesión. Solo el enunciado, sin las opciones: revelarlas es
    `MostrarOpcionesDeLaPregunta` (Iteración 2). La pregunta se persiste tal como se presentó.
    """

    sesion_id: UUID
    pregunta_actual_indice: int
    pregunta_id: UUID
    enunciado: str
    tipo: str
    ocurrido_en: datetime = field(default_factory=_ahora)

    @classmethod
    def desde_sesion(
        cls, sesion: ActividadEvaluativaEnVivo, enunciado: str, tipo: str
    ) -> SesionEnVivoIniciada:
        """Construye el evento a partir de una sesión recién iniciada y el enunciado presentado."""
        pregunta = sesion.pregunta_actual()  # levanta si la sesión no fue iniciada
        return cls(
            sesion_id=sesion.id,
            pregunta_actual_indice=sesion.pregunta_actual_indice or 0,
            pregunta_id=pregunta.pregunta_id,
            enunciado=enunciado,
            tipo=tipo,
        )

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.ocurrido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida: la pregunta tal como se presentó, sin opciones (versión 1)."""
        return {
            "sesion_id": str(self.sesion_id),
            "pregunta_actual_indice": self.pregunta_actual_indice,
            "pregunta": {
                "pregunta_id": str(self.pregunta_id),
                "enunciado": self.enunciado,
                "tipo": self.tipo,
            },
            "ocurrido_en": self.ocurrido_en.isoformat(),
        }

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> SesionEnVivoIniciada:
        """Inverso de `a_payload`."""
        return cls(
            sesion_id=UUID(payload["sesion_id"]),
            pregunta_actual_indice=payload.get("pregunta_actual_indice", 0),
            pregunta_id=UUID(payload["pregunta"]["pregunta_id"]),
            enunciado=payload["pregunta"]["enunciado"],
            tipo=payload["pregunta"]["tipo"],
            ocurrido_en=datetime.fromisoformat(payload["ocurrido_en"]),
        )


@dataclass(frozen=True)
class SiguientePreguntaPresentada:
    """El Docente avanzó — se presenta el enunciado de la siguiente pregunta (`US-6.2.6`).

    Mismo shape que `SesionEnVivoIniciada`: solo el enunciado, sin opciones.
    """

    sesion_id: UUID
    pregunta_actual_indice: int
    pregunta_id: UUID
    enunciado: str
    tipo: str
    ocurrido_en: datetime = field(default_factory=_ahora)

    @classmethod
    def desde_sesion(
        cls, sesion: ActividadEvaluativaEnVivo, enunciado: str, tipo: str
    ) -> SiguientePreguntaPresentada:
        """Construye el evento a partir de una sesión ya avanzada y el enunciado presentado."""
        pregunta = sesion.pregunta_actual()
        return cls(
            sesion_id=sesion.id,
            pregunta_actual_indice=sesion.pregunta_actual_indice or 0,
            pregunta_id=pregunta.pregunta_id,
            enunciado=enunciado,
            tipo=tipo,
        )

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.ocurrido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida: la pregunta tal como se presentó, sin opciones (versión 1)."""
        return {
            "sesion_id": str(self.sesion_id),
            "pregunta_actual_indice": self.pregunta_actual_indice,
            "pregunta": {
                "pregunta_id": str(self.pregunta_id),
                "enunciado": self.enunciado,
                "tipo": self.tipo,
            },
            "ocurrido_en": self.ocurrido_en.isoformat(),
        }

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> SiguientePreguntaPresentada:
        """Inverso de `a_payload`."""
        return cls(
            sesion_id=UUID(payload["sesion_id"]),
            pregunta_actual_indice=payload["pregunta_actual_indice"],
            pregunta_id=UUID(payload["pregunta"]["pregunta_id"]),
            enunciado=payload["pregunta"]["enunciado"],
            tipo=payload["pregunta"]["tipo"],
            ocurrido_en=datetime.fromisoformat(payload["ocurrido_en"]),
        )


@dataclass(frozen=True)
class OpcionesEnVivoMostradas:
    """El Docente reveló las opciones de la pregunta actual — arranca el temporizador.

    `opciones` es `None` para Verdadero/Falso. Nunca indica cuál es la correcta.
    """

    sesion_id: UUID
    pregunta_actual_indice: int
    pregunta_id: UUID
    opciones: list[str] | None
    ocurrido_en: datetime = field(default_factory=_ahora)

    @classmethod
    def desde_sesion(
        cls,
        sesion: ActividadEvaluativaEnVivo,
        opciones: list[str] | None,
        ocurrido_en: datetime,
    ) -> OpcionesEnVivoMostradas:
        """Construye el evento a partir de la sesión y las opciones de la pregunta actual."""
        pregunta = sesion.pregunta_actual()
        return cls(
            sesion_id=sesion.id,
            pregunta_actual_indice=sesion.pregunta_actual_indice or 0,
            pregunta_id=pregunta.pregunta_id,
            opciones=opciones,
            ocurrido_en=ocurrido_en,
        )

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.ocurrido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida del evento (versión 1)."""
        return {
            "sesion_id": str(self.sesion_id),
            "pregunta_actual_indice": self.pregunta_actual_indice,
            "pregunta_id": str(self.pregunta_id),
            "opciones": self.opciones,
            "ocurrido_en": self.ocurrido_en.isoformat(),
        }

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> OpcionesEnVivoMostradas:
        """Inverso de `a_payload`."""
        return cls(
            sesion_id=UUID(payload["sesion_id"]),
            pregunta_actual_indice=payload["pregunta_actual_indice"],
            pregunta_id=UUID(payload["pregunta_id"]),
            opciones=payload["opciones"],
            ocurrido_en=datetime.fromisoformat(payload["ocurrido_en"]),
        )


@dataclass(frozen=True)
class PreguntaEnVivoCerrada:
    """El Docente cerró la pregunta actual (`US-6.2.5`).

    Payload mínimo: el ranking y el histograma no se persisten, viven en los read models.
    """

    sesion_id: UUID
    pregunta_actual_indice: int
    pregunta_id: UUID
    ocurrido_en: datetime = field(default_factory=_ahora)

    @classmethod
    def desde_sesion(
        cls, sesion: ActividadEvaluativaEnVivo, ocurrido_en: datetime
    ) -> PreguntaEnVivoCerrada:
        """Construye el evento a partir de la sesión y su pregunta actual."""
        return cls(
            sesion_id=sesion.id,
            pregunta_actual_indice=sesion.pregunta_actual_indice or 0,
            pregunta_id=sesion.pregunta_actual().pregunta_id,
            ocurrido_en=ocurrido_en,
        )

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.ocurrido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida del evento (versión 1)."""
        return {
            "sesion_id": str(self.sesion_id),
            "pregunta_actual_indice": self.pregunta_actual_indice,
            "pregunta_id": str(self.pregunta_id),
            "ocurrido_en": self.ocurrido_en.isoformat(),
        }

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> PreguntaEnVivoCerrada:
        """Inverso de `a_payload`."""
        return cls(
            sesion_id=UUID(payload["sesion_id"]),
            pregunta_actual_indice=payload["pregunta_actual_indice"],
            pregunta_id=UUID(payload["pregunta_id"]),
            ocurrido_en=datetime.fromisoformat(payload["ocurrido_en"]),
        )


@dataclass(frozen=True)
class SesionEnVivoFinalizada:
    """El Docente dio por terminada la sesión (`US-6.2.7`).

    Payload mínimo: el ranking final no se persiste, vive en el read model.
    """

    sesion_id: UUID
    ocurrido_en: datetime = field(default_factory=_ahora)

    @classmethod
    def desde_sesion(
        cls, sesion: ActividadEvaluativaEnVivo, ocurrido_en: datetime
    ) -> SesionEnVivoFinalizada:
        """Construye el evento a partir de la sesión finalizada."""
        return cls(sesion_id=sesion.id, ocurrido_en=ocurrido_en)

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.ocurrido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida del evento (versión 1)."""
        return {
            "sesion_id": str(self.sesion_id),
            "ocurrido_en": self.ocurrido_en.isoformat(),
        }

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> SesionEnVivoFinalizada:
        """Inverso de `a_payload`."""
        return cls(
            sesion_id=UUID(payload["sesion_id"]),
            ocurrido_en=datetime.fromisoformat(payload["ocurrido_en"]),
        )


@dataclass(frozen=True)
class SesionEnVivoCancelada:
    """El Docente descartó una sesión que nunca se inició (`US-ADJ-58`, INV-AEV-10)."""

    sesion_id: UUID
    ocurrido_en: datetime = field(default_factory=_ahora)

    @classmethod
    def desde_sesion(
        cls, sesion: ActividadEvaluativaEnVivo, ocurrido_en: datetime
    ) -> SesionEnVivoCancelada:
        """Construye el evento a partir de la sesión cancelada."""
        return cls(sesion_id=sesion.id, ocurrido_en=ocurrido_en)

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.ocurrido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida del evento (versión 1)."""
        return {
            "sesion_id": str(self.sesion_id),
            "ocurrido_en": self.ocurrido_en.isoformat(),
        }

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> SesionEnVivoCancelada:
        """Inverso de `a_payload`."""
        return cls(
            sesion_id=UUID(payload["sesion_id"]),
            ocurrido_en=datetime.fromisoformat(payload["ocurrido_en"]),
        )


@dataclass(frozen=True)
class RespuestaEnVivoRegistrada:
    """Un Estudiante respondió la pregunta actual — evento repetible de su `ParticipacionEnVivo`."""

    sesion_id: UUID
    estudiante_id: UUID
    pregunta_id: UUID
    contenido: dict[str, Any]
    es_correcta: bool
    tiempo_respuesta_segundos: float
    puntaje: int
    ocurrido_en: datetime = field(default_factory=_ahora)

    @classmethod
    def desde_respuesta(
        cls, participacion: ParticipacionEnVivo, respuesta: RespuestaEnVivo
    ) -> RespuestaEnVivoRegistrada:
        """Construye el evento a partir de la participación y la respuesta recién registrada."""
        return cls(
            sesion_id=participacion.sesion_id,
            estudiante_id=participacion.estudiante_id,
            pregunta_id=respuesta.pregunta_id,
            contenido=respuesta.contenido,
            es_correcta=respuesta.es_correcta,
            tiempo_respuesta_segundos=respuesta.tiempo_respuesta_segundos,
            puntaje=respuesta.puntaje,
        )

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.ocurrido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida del evento (versión 1)."""
        return {
            "sesion_id": str(self.sesion_id),
            "estudiante_id": str(self.estudiante_id),
            "pregunta_id": str(self.pregunta_id),
            "contenido": self.contenido,
            "es_correcta": self.es_correcta,
            "tiempo_respuesta_segundos": self.tiempo_respuesta_segundos,
            "puntaje": self.puntaje,
            "ocurrido_en": self.ocurrido_en.isoformat(),
        }

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> RespuestaEnVivoRegistrada:
        """Inverso de `a_payload`."""
        return cls(
            sesion_id=UUID(payload["sesion_id"]),
            estudiante_id=UUID(payload["estudiante_id"]),
            pregunta_id=UUID(payload["pregunta_id"]),
            contenido=payload["contenido"],
            es_correcta=payload["es_correcta"],
            tiempo_respuesta_segundos=payload["tiempo_respuesta_segundos"],
            puntaje=payload["puntaje"],
            ocurrido_en=datetime.fromisoformat(payload["ocurrido_en"]),
        )
