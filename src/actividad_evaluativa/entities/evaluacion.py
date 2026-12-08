"""Aggregate `Evaluacion` (`BC-actividad-evaluativa-modelo.md` §3, §5)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Any
from uuid import UUID, uuid4, uuid5

from src.actividad_evaluativa.entities.errors import (
    EvaluacionNoSuspendida,
    EvaluacionSuspendida,
    EvaluacionYaFinalizada,
    EvaluacionYaSuspendida,
    IntentosAgotados,
    PreguntaNoAsignada,
)
from src.actividad_evaluativa.entities.eventos import (
    EvaluacionFinalizada as EvaluacionFinalizadaEvento,
)
from src.actividad_evaluativa.entities.eventos import (
    EvaluacionIniciada,
    EvaluacionReanudada,
    RespuestaRegistrada,
)
from src.actividad_evaluativa.entities.eventos import (
    EvaluacionSuspendida as EvaluacionSuspendidaEvento,
)
from src.actividad_evaluativa.entities.eventos_base import EventoDeDominio
from src.actividad_evaluativa.entities.pregunta_asignada import PreguntaAsignada

_NAMESPACE_EVALUACION = UUID("a3f1c2d4-6b8e-4a1f-9c3d-2e5f7a8b9c0d")


class EstadoEvaluacion(StrEnum):
    """Estados del ciclo de vida de una `Evaluacion` (`BC-actividad-evaluativa-modelo.md` §5).

    `US-3.1.3` produce `EN_CURSO`, `SUSPENDIDA` llega con `US-3.2.2`, `FINALIZADA` (terminal)
    con `US-3.2.3`.
    """

    EN_CURSO = "EnCurso"
    SUSPENDIDA = "Suspendida"
    FINALIZADA = "Finalizada"


@dataclass(frozen=True)
class Respuesta:
    """Una confirmación del estudiante para una pregunta — Entity, `id` propio (INV-AE-09).

    Inmutable una vez creada: `RegistrarRespuesta` nunca modifica ni borra una `Respuesta`
    existente, solo agrega una nueva (`BC-actividad-evaluativa-modelo.md` §5).
    """

    id: UUID
    pregunta_id: UUID
    numero_intento: int
    contenido: dict[str, Any]
    es_correcta: bool
    confirmada_en: datetime


@dataclass
class Evaluacion:
    """Recorrido de un Estudiante particular dentro de una `ActividadEvaluativaPeriodoAbierto`.

    Un aggregate por `(actividad_id, estudiante_id)`, con `id` propio pero determinístico
    (`id_para`) — el stream del event store se indexa por ese id, que sirve a la vez de
    mecanismo de idempotencia (INV-AE-06): dos `IniciarEvaluacion` del mismo par resuelven al
    mismo stream.
    """

    id: UUID
    actividad_id: UUID
    estudiante_id: UUID
    preguntas_asignadas: list[PreguntaAsignada]
    iniciada_en: datetime
    estado: EstadoEvaluacion = field(default=EstadoEvaluacion.EN_CURSO)
    respuestas: list[Respuesta] = field(default_factory=list)
    finalizada_en: datetime | None = None

    @staticmethod
    def id_para(actividad_id: UUID, estudiante_id: UUID) -> UUID:
        """Deriva el id determinístico del par `(actividad_id, estudiante_id)`.

        No es un `uuid4` aleatorio: es la clave natural del aggregate, codificada como UUID
        para poder usarla como `aggregate_id` del event store sin ensanchar ningún puerto con
        una búsqueda por par (mismo criterio de `US-3.1.2`/`US-2.1.9`).
        """
        return uuid5(_NAMESPACE_EVALUACION, f"{actividad_id}:{estudiante_id}")

    @staticmethod
    def armar_preguntas_asignadas(ids_muestreados: list[UUID]) -> list[PreguntaAsignada]:
        """Arma la lista de `PreguntaAsignada` a partir de una muestra ya sampleada.

        `orden` es la posición dentro de la muestra — el sampleo aleatorio en sí (RF-12) es
        responsabilidad del Use Case, que no conoce la construcción del Value Object.
        """
        return [
            PreguntaAsignada(pregunta_id=pregunta_id, orden=orden)
            for orden, pregunta_id in enumerate(ids_muestreados)
        ]

    @staticmethod
    def crear(
        actividad_id: UUID,
        estudiante_id: UUID,
        preguntas_asignadas: list[PreguntaAsignada],
        ahora: datetime,
    ) -> tuple[Evaluacion, EvaluacionIniciada]:
        """Crea la `Evaluacion` con el set de preguntas ya fijado (INV-AE-05) y emite su evento.

        Sin validación propia — INV-AE-05/06 y `FueraDePeriodo` son responsabilidad del Use
        Case, que necesita el event store y la `ActividadEvaluativaPeriodoAbierto` cargada.
        """
        evento = EvaluacionIniciada(
            evaluacion_id=Evaluacion.id_para(actividad_id, estudiante_id),
            actividad_id=actividad_id,
            estudiante_id=estudiante_id,
            preguntas_asignadas=preguntas_asignadas,
            ocurrido_en=ahora,
        )
        return _desde_inicio(evento), evento

    @staticmethod
    def reconstruir(eventos: list[EventoDeDominio]) -> Evaluacion:
        """Reconstruye la `Evaluacion` reproduciendo su stream completo (replay, `ADR-002`).

        El primer evento es siempre `EvaluacionIniciada`; los siguientes se aplican con la misma
        función que usa cada operación al emitirlos — el stream nunca reordena ni reemplaza
        eventos existentes.
        """
        primero = eventos[0]
        assert isinstance(primero, EvaluacionIniciada)
        evaluacion = _desde_inicio(primero)
        for evento in eventos[1:]:
            _aplicar_evento(evaluacion, evento)
        return evaluacion

    def registrar_respuesta(
        self,
        pregunta_id: UUID,
        cantidad_intentos_permitidos: int,
        contenido: dict[str, Any],
        es_correcta: bool,
        ahora: datetime,
    ) -> RespuestaRegistrada:
        """Agrega una `Respuesta` (INV-AE-07/08/09/12) y devuelve el evento emitido."""
        numero_intento = self.validar_para_registrar_respuesta(
            pregunta_id, cantidad_intentos_permitidos
        )
        evento = RespuestaRegistrada(
            respuesta_id=uuid4(),
            evaluacion_id=self.id,
            pregunta_id=pregunta_id,
            numero_intento=numero_intento,
            contenido=contenido,
            es_correcta=es_correcta,
            ocurrido_en=ahora,
        )
        _aplicar_evento(self, evento)
        return evento

    def suspender(self, actor: str, ahora: datetime) -> EvaluacionSuspendidaEvento:
        """Pausa la evaluación (INV-AE-12) y devuelve el evento emitido."""
        self.validar_para_suspender()
        evento = EvaluacionSuspendidaEvento(evaluacion_id=self.id, actor=actor, ocurrido_en=ahora)
        _aplicar_evento(self, evento)
        return evento

    def reanudar(self, ahora: datetime) -> EvaluacionReanudada:
        """Retoma la evaluación (INV-AE-11) y devuelve el evento emitido."""
        self.validar_para_reanudar()
        evento = EvaluacionReanudada(evaluacion_id=self.id, ocurrido_en=ahora)
        _aplicar_evento(self, evento)
        return evento

    def finalizar(self, actor: str, ahora: datetime) -> EvaluacionFinalizadaEvento:
        """Cierra la evaluación y devuelve el evento emitido."""
        self.validar_para_finalizar()
        evento = EvaluacionFinalizadaEvento(evaluacion_id=self.id, actor=actor, ocurrido_en=ahora)
        _aplicar_evento(self, evento)
        return evento

    def contar_respuestas_de(self, pregunta_id: UUID) -> int:
        """Cuenta las `Respuesta` ya registradas para `pregunta_id` — sostiene INV-AE-08."""
        return sum(1 for respuesta in self.respuestas if respuesta.pregunta_id == pregunta_id)

    def validar_para_registrar_respuesta(
        self, pregunta_id: UUID, cantidad_intentos_permitidos: int
    ) -> int:
        """Valida INV-AE-07/08/12 y devuelve el `numero_intento` de la nueva `Respuesta`.

        El Use Case lo llama antes de consultar la corrección a Banco de Preguntas; la
        respuesta la agrega `registrar_respuesta`. No muta `self.respuestas`.
        """
        return _validar_para_registrar_respuesta(self, pregunta_id, cantidad_intentos_permitidos)

    def validar_para_suspender(self) -> None:
        """Valida INV-AE-12 para `SuspenderEvaluacion` — no muta `self.estado`.

        No valida período vigente: pausar debe poder hacerse incluso si la actividad ya
        venció (la revalidación de vigencia ocurre recién al reanudar o registrar respuesta).
        """
        _validar_para_suspender(self)

    def validar_para_reanudar(self) -> None:
        """Valida INV-AE-11 para `ReanudarEvaluacion` — no muta `self.estado`."""
        _validar_para_reanudar(self)

    def validar_para_finalizar(self) -> None:
        """Valida que la `Evaluacion` no esté ya `Finalizada` — no muta `self.estado`."""
        _validar_para_finalizar(self)

    def respuesta_vigente_de(self, pregunta_id: UUID) -> Respuesta | None:
        """Devuelve la `Respuesta` vigente de `pregunta_id` (INV-AE-09), o `None` si no respondió.

        La vigente es la de `confirmada_en` más reciente entre los reintentos de esa pregunta —
        usada por `ObtenerRevisionEvaluacion` (RF-13) para no exponer respuestas superadas.
        """
        respuestas_de_la_pregunta = [
            respuesta for respuesta in self.respuestas if respuesta.pregunta_id == pregunta_id
        ]
        if not respuestas_de_la_pregunta:
            return None
        return max(respuestas_de_la_pregunta, key=lambda respuesta: respuesta.confirmada_en)


def _validar_para_suspender(evaluacion: Evaluacion) -> None:
    """Implementa INV-AE-12 para `validar_para_suspender` (misma extracción que INV-AE-07/08/12)."""
    if evaluacion.estado is EstadoEvaluacion.SUSPENDIDA:
        raise EvaluacionYaSuspendida(evaluacion.id)
    if evaluacion.estado is EstadoEvaluacion.FINALIZADA:
        raise EvaluacionYaFinalizada(evaluacion.id)


def _validar_para_reanudar(evaluacion: Evaluacion) -> None:
    """Implementa INV-AE-11 para `validar_para_reanudar` (misma extracción que INV-AE-07/08/12)."""
    if evaluacion.estado is EstadoEvaluacion.EN_CURSO:
        raise EvaluacionNoSuspendida(evaluacion.id)
    if evaluacion.estado is EstadoEvaluacion.FINALIZADA:
        raise EvaluacionYaFinalizada(evaluacion.id)


def _validar_para_finalizar(evaluacion: Evaluacion) -> None:
    """Implementa el único rechazo de `validar_para_finalizar` — ya `Finalizada`.

    `FinalizarEvaluacion` es válido desde `EnCurso` o `Suspendida` — no hay más restricciones
    (a diferencia de `SuspenderEvaluacion`/`ReanudarEvaluacion`, no valida período vigente).
    """
    if evaluacion.estado is EstadoEvaluacion.FINALIZADA:
        raise EvaluacionYaFinalizada(evaluacion.id)


def _desde_inicio(evento: EvaluacionIniciada) -> Evaluacion:
    """Estado inicial que fija el primer evento del stream."""
    return Evaluacion(
        id=evento.evaluacion_id,
        actividad_id=evento.actividad_id,
        estudiante_id=evento.estudiante_id,
        preguntas_asignadas=evento.preguntas_asignadas,
        iniciada_en=evento.ocurrido_en,
    )


def _aplicar_evento(evaluacion: Evaluacion, evento: EventoDeDominio) -> None:
    """Cambia el estado según el evento: la usan las operaciones al emitir y `reconstruir`."""
    if isinstance(evento, RespuestaRegistrada):
        evaluacion.respuestas.append(
            Respuesta(
                id=evento.respuesta_id,
                pregunta_id=evento.pregunta_id,
                numero_intento=evento.numero_intento,
                contenido=evento.contenido,
                es_correcta=evento.es_correcta,
                confirmada_en=evento.ocurrido_en,
            )
        )
    elif isinstance(evento, EvaluacionSuspendidaEvento):
        evaluacion.estado = EstadoEvaluacion.SUSPENDIDA
    elif isinstance(evento, EvaluacionReanudada):
        evaluacion.estado = EstadoEvaluacion.EN_CURSO
    elif isinstance(evento, EvaluacionFinalizadaEvento):
        evaluacion.estado = EstadoEvaluacion.FINALIZADA
        evaluacion.finalizada_en = evento.ocurrido_en


def _validar_para_registrar_respuesta(
    evaluacion: Evaluacion, pregunta_id: UUID, cantidad_intentos_permitidos: int
) -> int:
    """Implementa INV-AE-07/08/12 para `validar_para_registrar_respuesta`.

    Las reglas del agregado viven como funciones del módulo (`_validar_para_*`) y los métodos
    públicos de `Evaluacion` delegan en ellas: es el estilo de este BC y se mantiene a propósito
    (`US-12.2.6`).
    """
    if evaluacion.estado is EstadoEvaluacion.SUSPENDIDA:
        raise EvaluacionSuspendida(evaluacion.id)
    if evaluacion.estado is EstadoEvaluacion.FINALIZADA:
        raise EvaluacionYaFinalizada(evaluacion.id)
    if not any(p.pregunta_id == pregunta_id for p in evaluacion.preguntas_asignadas):
        raise PreguntaNoAsignada(evaluacion.id, pregunta_id)

    numero_intento = evaluacion.contar_respuestas_de(pregunta_id) + 1
    if numero_intento > cantidad_intentos_permitidos:
        raise IntentosAgotados(pregunta_id, cantidad_intentos_permitidos)

    return numero_intento
