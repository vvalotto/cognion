"""Eventos de dominio emitidos por el BC Actividad Evaluativa."""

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
    from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
        ActividadEvaluativaPeriodoAbierto,
    )


def _ahora() -> datetime:
    """Devuelve el instante actual en UTC."""
    return datetime.now(UTC)


@dataclass(frozen=True)
class ActividadEvaluativaCreada:
    """Se dio de alta una `ActividadEvaluativaPeriodoAbierto` nueva — primer evento de su stream."""

    actividad_id: UUID
    materia_id: UUID
    fecha_apertura: datetime
    fecha_cierre: datetime
    cantidad_preguntas: int
    cantidad_intentos_permitidos: int
    titulo: str = ""
    comisiones_ids: frozenset[UUID] = field(default_factory=frozenset)
    """Vacío = visible para todas las Comisiones de la Materia (ver
    `ActividadEvaluativaPeriodoAbierto.comisiones_ids`)."""
    unidad_tematica: str | None = None
    """`None` = cualquier unidad temática del banco de la Materia, combinable con `tema` (ver
    `ActividadEvaluativaPeriodoAbierto.unidad_tematica`)."""
    tema: str | None = None
    """`None` = cualquier tema del banco de la Materia (ver
    `ActividadEvaluativaPeriodoAbierto.tema`)."""
    ocurrido_en: datetime = field(default_factory=_ahora)

    @classmethod
    def desde_actividad(
        cls, actividad: ActividadEvaluativaPeriodoAbierto
    ) -> ActividadEvaluativaCreada:
        """Construye el evento a partir de una `ActividadEvaluativaPeriodoAbierto` recién creada.

        Mueve la construcción fuera de `CrearActividadPeriodoAbiertoUseCase` — ese Use Case no
        necesita conocer los campos del evento, solo delegar (mismo criterio ya aplicado en
        `Evaluacion.armar_preguntas_asignadas`, `US-3.1.3`).
        """
        return cls(
            actividad_id=actividad.id,
            materia_id=actividad.materia_id,
            fecha_apertura=actividad.fecha_apertura,
            fecha_cierre=actividad.fecha_cierre,
            cantidad_preguntas=actividad.cantidad_preguntas,
            cantidad_intentos_permitidos=actividad.cantidad_intentos_permitidos,
            titulo=actividad.titulo,
            comisiones_ids=actividad.comisiones_ids,
            unidad_tematica=actividad.unidad_tematica,
            tema=actividad.tema,
        )

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.ocurrido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida del evento (versión 1)."""
        return {
            "actividad_id": str(self.actividad_id),
            "materia_id": str(self.materia_id),
            "fecha_apertura": self.fecha_apertura.isoformat(),
            "fecha_cierre": self.fecha_cierre.isoformat(),
            "cantidad_preguntas": self.cantidad_preguntas,
            "cantidad_intentos_permitidos": self.cantidad_intentos_permitidos,
            "titulo": self.titulo,
            "comisiones_ids": [str(c) for c in self.comisiones_ids],
            "unidad_tematica": self.unidad_tematica,
            "tema": self.tema,
            "ocurrido_en": self.ocurrido_en.isoformat(),
        }

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> ActividadEvaluativaCreada:
        """Inverso de `a_payload`."""
        return cls(
            actividad_id=UUID(payload["actividad_id"]),
            materia_id=UUID(payload["materia_id"]),
            fecha_apertura=datetime.fromisoformat(payload["fecha_apertura"]),
            fecha_cierre=datetime.fromisoformat(payload["fecha_cierre"]),
            cantidad_preguntas=int(payload["cantidad_preguntas"]),
            cantidad_intentos_permitidos=int(payload["cantidad_intentos_permitidos"]),
            titulo=payload.get("titulo", ""),
            comisiones_ids=frozenset(UUID(c) for c in payload.get("comisiones_ids", [])),
            unidad_tematica=payload.get("unidad_tematica") or None,
            tema=payload.get("tema") or None,
            ocurrido_en=datetime.fromisoformat(payload["ocurrido_en"]),
        )


@dataclass(frozen=True)
class PeriodoDisponibilidadModificado:
    """Se modificó `fecha_cierre` de una actividad vigente (RF-11b, `US-3.3.1`).

    Segundo evento posible del stream de `ActividadEvaluativaPeriodoAbierto` — hasta esta US
    el aggregate nunca tenía más de un evento (`ActividadEvaluativaCreada`).
    """

    actividad_id: UUID
    nueva_fecha_cierre: datetime
    ocurrido_en: datetime = field(default_factory=_ahora)

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.ocurrido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida del evento (versión 1)."""
        return {
            "actividad_id": str(self.actividad_id),
            "nueva_fecha_cierre": self.nueva_fecha_cierre.isoformat(),
            "ocurrido_en": self.ocurrido_en.isoformat(),
        }

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> PeriodoDisponibilidadModificado:
        """Inverso de `a_payload`."""
        return cls(
            actividad_id=UUID(payload["actividad_id"]),
            nueva_fecha_cierre=datetime.fromisoformat(payload["nueva_fecha_cierre"]),
            ocurrido_en=datetime.fromisoformat(payload["ocurrido_en"]),
        )


@dataclass(frozen=True)
class TituloActividadModificado:
    """Se editó `titulo` de una actividad (`US-ADJ-10`).

    Cuarto evento posible del stream de `ActividadEvaluativaPeriodoAbierto`. Sin invariantes
    de dominio — a diferencia de `PeriodoDisponibilidadModificado`, se aplica sin importar si
    la actividad ya está cerrada manualmente.
    """

    actividad_id: UUID
    nuevo_titulo: str
    ocurrido_en: datetime = field(default_factory=_ahora)

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.ocurrido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida del evento (versión 1)."""
        return {
            "actividad_id": str(self.actividad_id),
            "nuevo_titulo": self.nuevo_titulo,
            "ocurrido_en": self.ocurrido_en.isoformat(),
        }

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> TituloActividadModificado:
        """Inverso de `a_payload`."""
        return cls(
            actividad_id=UUID(payload["actividad_id"]),
            nuevo_titulo=payload["nuevo_titulo"],
            ocurrido_en=datetime.fromisoformat(payload["ocurrido_en"]),
        )


@dataclass(frozen=True)
class ActividadEvaluativaCerrada:
    """Se cerró manualmente una actividad — terminal (INV-AE-04b, `US-3.3.2`).

    Tercer evento posible del stream de `ActividadEvaluativaPeriodoAbierto`. A diferencia de
    `PeriodoDisponibilidadModificado`, no admite revertirse: una vez emitido, ningún otro
    comando sobre esta actividad tiene efecto.
    """

    actividad_id: UUID
    ocurrido_en: datetime = field(default_factory=_ahora)

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.ocurrido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida del evento (versión 1)."""
        return {
            "actividad_id": str(self.actividad_id),
            "ocurrido_en": self.ocurrido_en.isoformat(),
        }

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> ActividadEvaluativaCerrada:
        """Inverso de `a_payload`."""
        return cls(
            actividad_id=UUID(payload["actividad_id"]),
            ocurrido_en=datetime.fromisoformat(payload["ocurrido_en"]),
        )


@dataclass(frozen=True)
class EvaluacionIniciada:
    """Se fijó el set de preguntas de un Estudiante — primer evento del stream de `Evaluacion`.

    Primer evento de la `Evaluacion`: fija `preguntas_asignadas` de forma permanente
    (INV-AE-05). A partir de `US-3.2.1` el stream puede tener eventos posteriores
    (`RespuestaRegistrada`) — este sigue siendo siempre el primero.
    """

    evaluacion_id: UUID
    actividad_id: UUID
    estudiante_id: UUID
    preguntas_asignadas: list[PreguntaAsignada]
    ocurrido_en: datetime = field(default_factory=_ahora)

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.ocurrido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida del evento (versión 1)."""
        return {
            "evaluacion_id": str(self.evaluacion_id),
            "actividad_id": str(self.actividad_id),
            "estudiante_id": str(self.estudiante_id),
            "preguntas_asignadas": preguntas_a_payload(self.preguntas_asignadas),
            "ocurrido_en": self.ocurrido_en.isoformat(),
        }

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> EvaluacionIniciada:
        """Inverso de `a_payload`."""
        return cls(
            evaluacion_id=UUID(payload["evaluacion_id"]),
            actividad_id=UUID(payload["actividad_id"]),
            estudiante_id=UUID(payload["estudiante_id"]),
            preguntas_asignadas=preguntas_desde_payload(payload["preguntas_asignadas"]),
            ocurrido_en=datetime.fromisoformat(payload["ocurrido_en"]),
        )


@dataclass(frozen=True)
class RespuestaRegistrada:
    """Se confirmó una `Respuesta` — evento repetible del stream de `Evaluacion` (INV-AE-09).

    Cada confirmación del estudiante agrega un evento nuevo, nunca modifica uno existente.
    """

    respuesta_id: UUID
    evaluacion_id: UUID
    pregunta_id: UUID
    numero_intento: int
    contenido: dict[str, Any]
    es_correcta: bool
    ocurrido_en: datetime = field(default_factory=_ahora)

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.ocurrido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida del evento (versión 1)."""
        return {
            "respuesta_id": str(self.respuesta_id),
            "evaluacion_id": str(self.evaluacion_id),
            "pregunta_id": str(self.pregunta_id),
            "numero_intento": self.numero_intento,
            "contenido": self.contenido,
            "es_correcta": self.es_correcta,
            "ocurrido_en": self.ocurrido_en.isoformat(),
        }

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> RespuestaRegistrada:
        """Inverso de `a_payload`."""
        return cls(
            respuesta_id=UUID(payload["respuesta_id"]),
            evaluacion_id=UUID(payload["evaluacion_id"]),
            pregunta_id=UUID(payload["pregunta_id"]),
            numero_intento=payload["numero_intento"],
            contenido=payload["contenido"],
            es_correcta=payload["es_correcta"],
            ocurrido_en=datetime.fromisoformat(payload["ocurrido_en"]),
        )


@dataclass(frozen=True)
class EvaluacionSuspendida:
    """Se pausó una `Evaluacion` `EnCurso` — mismo hecho de dominio sin importar el actor.

    `actor` distingue quién disparó la pausa (`"estudiante"` en `US-3.2.2`, `"sistema"` cuando
    `US-3.2.4` reutilice este evento desde el `VerificadorDeVencimientos`) — no cambia el
    invariante que se cumple en ambos casos (INV-AE-12).
    """

    evaluacion_id: UUID
    actor: str
    ocurrido_en: datetime = field(default_factory=_ahora)

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.ocurrido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida del evento (versión 1)."""
        return {
            "evaluacion_id": str(self.evaluacion_id),
            "actor": self.actor,
            "ocurrido_en": self.ocurrido_en.isoformat(),
        }

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> EvaluacionSuspendida:
        """Inverso de `a_payload`."""
        return cls(
            evaluacion_id=UUID(payload["evaluacion_id"]),
            actor=payload["actor"],
            ocurrido_en=datetime.fromisoformat(payload["ocurrido_en"]),
        )


@dataclass(frozen=True)
class EvaluacionReanudada:
    """Se retomó una `Evaluacion` `Suspendida` — vuelve a `EnCurso`, mismo set y `respuestas`."""

    evaluacion_id: UUID
    ocurrido_en: datetime = field(default_factory=_ahora)

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.ocurrido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida del evento (versión 1)."""
        return {
            "evaluacion_id": str(self.evaluacion_id),
            "ocurrido_en": self.ocurrido_en.isoformat(),
        }

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> EvaluacionReanudada:
        """Inverso de `a_payload`."""
        return cls(
            evaluacion_id=UUID(payload["evaluacion_id"]),
            ocurrido_en=datetime.fromisoformat(payload["ocurrido_en"]),
        )


@dataclass(frozen=True)
class EvaluacionFinalizada:
    """Se cerró una `Evaluacion` `EnCurso`/`Suspendida` — mismo hecho de dominio sin actor fijo.

    `actor` distingue quién disparó el cierre (`"estudiante"` en `US-3.2.3`, `"sistema"` cuando
    `US-3.2.4` reutilice este evento desde el `VerificadorDeVencimientos`) — mismo criterio que
    `EvaluacionSuspendida`. Habilita `ObtenerRevisionEvaluacion` (RF-13).
    """

    evaluacion_id: UUID
    actor: str
    ocurrido_en: datetime = field(default_factory=_ahora)

    @property
    def instante(self) -> datetime:
        """Momento en que ocurrió el hecho."""
        return self.ocurrido_en

    def a_payload(self) -> dict[str, Any]:
        """Forma persistida del evento (versión 1)."""
        return {
            "evaluacion_id": str(self.evaluacion_id),
            "actor": self.actor,
            "ocurrido_en": self.ocurrido_en.isoformat(),
        }

    @classmethod
    def desde_payload(cls, payload: dict[str, Any]) -> EvaluacionFinalizada:
        """Inverso de `a_payload`."""
        return cls(
            evaluacion_id=UUID(payload["evaluacion_id"]),
            actor=payload["actor"],
            ocurrido_en=datetime.fromisoformat(payload["ocurrido_en"]),
        )
