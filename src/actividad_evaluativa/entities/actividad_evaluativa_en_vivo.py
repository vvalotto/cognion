"""Aggregate `ActividadEvaluativaEnVivo` (`BC-actividad-evaluativa-modelo.md` §14)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from uuid import UUID, uuid4

from src.actividad_evaluativa.entities.errors import (
    OpcionesNoMostradasTodavia,
    PreguntaNoActual,
    PreguntaYaCerrada,
    SesionNoEnCurso,
    SesionYaCancelada,
    SesionYaFinalizada,
    SesionYaIniciada,
    TiempoAgotado,
    TiempoLimiteInvalido,
)
from src.actividad_evaluativa.entities.eventos_base import EventoDeDominio
from src.actividad_evaluativa.entities.eventos_en_vivo import (
    OpcionesEnVivoMostradas,
    PreguntaEnVivoCerrada,
    SesionEnVivoCancelada,
    SesionEnVivoCreada,
    SesionEnVivoFinalizada,
    SesionEnVivoIniciada,
    SiguientePreguntaPresentada,
)
from src.actividad_evaluativa.entities.pregunta_asignada import PreguntaAsignada
from src.actividad_evaluativa.entities.vigencia import rechazar_sesion_eliminada


class EstadoSesionEnVivo(StrEnum):
    """Estados posibles de una sesión en vivo."""

    EN_ESPERA = "EnEspera"
    EN_CURSO = "EnCurso"
    FINALIZADA = "Finalizada"
    CANCELADA = "Cancelada"
    """Terminal: el Docente la descartó sin iniciarla (`US-ADJ-58`, INV-AEV-10)."""


@dataclass
class ActividadEvaluativaEnVivo:
    """Sesión sincrónica dirigida por el Docente para una Comisión puntual (`ADR-015`).

    Igual que `ActividadEvaluativaPeriodoAbierto`, no crece con la cantidad de estudiantes ni de
    respuestas — esas viven en `ParticipacionEnVivo`. Acá se crea, se cancela y se finaliza; la
    conducción de la pregunta actual (iniciar, avanzar, mostrar opciones, cerrar) la opera
    `ConduccionDePregunta` sobre esta sesión (`US-12.3.2`).
    """

    id: UUID
    comision_id: UUID
    materia_id: UUID
    preguntas: list[PreguntaAsignada]
    tiempo_limite_por_pregunta_segundos: int
    unidad_tematica: str | None = field(default=None)
    """`None` (default) significa "cualquier unidad", combinable con `tema` (AND)."""
    tema: str | None = field(default=None)
    """`None` (default) significa "cualquier tema" del banco de la Materia."""
    estado: EstadoSesionEnVivo = field(default=EstadoSesionEnVivo.EN_ESPERA)
    pregunta_actual_indice: int | None = field(default=None)
    opciones_mostradas: bool = field(default=False)
    opciones_mostradas_en: datetime | None = field(default=None)
    """Instante de `OpcionesEnVivoMostradas`: referencia de `tiempo_respuesta` (INV-AEV-08)."""
    pregunta_actual_cerrada: bool = field(default=False)

    @staticmethod
    def crear(
        comision_id: UUID,
        materia_id: UUID,
        preguntas: list[PreguntaAsignada],
        tiempo_limite_por_pregunta_segundos: int,
        unidad_tematica: str | None = None,
        tema: str | None = None,
        *,
        ahora: datetime,
    ) -> tuple[ActividadEvaluativaEnVivo, SesionEnVivoCreada]:
        """Crea la sesión en `EnEspera` con el set de preguntas ya fijado, validando INV-AEV-02.

        INV-AEV-01 (preguntas suficientes en el banco) no se valida acá — requiere consultar a
        BC Banco de Preguntas vía puerto, responsabilidad del Use Case
        (`CrearSesionEnVivoUseCase`).
        """
        if tiempo_limite_por_pregunta_segundos <= 0:
            raise TiempoLimiteInvalido(tiempo_limite_por_pregunta_segundos)

        evento = SesionEnVivoCreada(
            sesion_id=uuid4(),
            comision_id=comision_id,
            materia_id=materia_id,
            preguntas=preguntas,
            tiempo_limite_por_pregunta_segundos=tiempo_limite_por_pregunta_segundos,
            unidad_tematica=unidad_tematica or None,
            tema=tema or None,
            ocurrido_en=ahora,
        )
        return _desde_creacion(evento), evento

    @staticmethod
    def reconstruir(eventos: list[EventoDeDominio]) -> ActividadEvaluativaEnVivo:
        """Reconstruye la sesión reproduciendo su stream completo (replay, `ADR-002`).

        El primer evento es siempre `SesionEnVivoCreada`; los siguientes se aplican con la misma
        función que usa cada operación al emitirlos.

        Levanta `SesionNoExiste` si la sesión fue eliminada (`US-MF-02`): quien lee muchas
        sesiones a la vez las descarta antes con `vigencia.fue_eliminada`.
        """
        primero = eventos[0]
        assert isinstance(primero, SesionEnVivoCreada)
        rechazar_sesion_eliminada(eventos, primero.sesion_id)
        sesion = _desde_creacion(primero)
        for evento in eventos[1:]:
            aplicar_evento(sesion, evento)
        return sesion

    def validar_para_unirse(self) -> None:
        """Valida que la sesión admita nuevas uniones — rechaza si está `Finalizada` o `Cancelada`.

        Una sesión `EnEspera` o ya `EnCurso` admite la unión (unión tardía, `US-6.1.3`). No muta
        `self` (mismo criterio que `Evaluacion.validar_para_suspender`).
        """
        rechazar_si_cancelada(self)
        if self.estado == EstadoSesionEnVivo.FINALIZADA:
            raise SesionYaFinalizada(self.id)

    def cancelar(self, ahora: datetime) -> SesionEnVivoCancelada:
        """Descarta una sesión que nunca se inició: pasa a `Cancelada` (`US-ADJ-58`, INV-AEV-10).

        Levanta `SesionYaCancelada` o `SesionYaIniciada` (ya `EnCurso` o `Finalizada`) sin mutar.
        Una sesión iniciada se termina con `finalizar()`.
        """
        _validar_para_cancelar(self)
        evento = SesionEnVivoCancelada(sesion_id=self.id, ocurrido_en=ahora)
        aplicar_evento(self, evento)
        return evento

    def finalizar(self, ahora: datetime) -> SesionEnVivoFinalizada:
        """Da por terminada la sesión: pasa a `Finalizada` (`US-6.2.7`).

        Levanta `SesionYaFinalizada` o `SesionNoEnCurso` sin mutar. Se puede finalizar antes de
        agotar el set de preguntas y en cualquier etapa de la pregunta actual (INV-AEV-03
        modificado por `US-ADJ-58`): una pregunta abierta queda sin cerrar, sin histograma, y las
        respuestas que ya recibió cuentan para el ranking.
        """
        _validar_para_finalizar(self)
        evento = SesionEnVivoFinalizada(sesion_id=self.id, ocurrido_en=ahora)
        aplicar_evento(self, evento)
        return evento

    def validar_para_responder(self, pregunta_id: UUID, ahora: datetime) -> float:
        """Valida que `pregunta_id` admita una respuesta y devuelve el tiempo de respuesta (s).

        No muta `self`. El tiempo se mide en el servidor desde `opciones_mostradas_en`
        (`US-6.2.4`); el rechazo por `TiempoAgotado` (INV-AEV-08) no depende de que el Docente
        haya cerrado la pregunta.
        """
        return _validar_para_responder(self, pregunta_id, ahora)

    def pregunta_actual(self) -> PreguntaAsignada:
        """Devuelve la pregunta actual — solo válido con la sesión ya iniciada."""
        if self.pregunta_actual_indice is None:
            raise ValueError("La sesión todavía no tiene una pregunta actual.")
        return self.preguntas[self.pregunta_actual_indice]


def _validar_para_finalizar(sesion: ActividadEvaluativaEnVivo) -> None:
    """Rechaza finalizar si ya estaba `Finalizada` o si no está `EnCurso` (EnEspera, Cancelada)."""
    if sesion.estado == EstadoSesionEnVivo.FINALIZADA:
        raise SesionYaFinalizada(sesion.id)
    if sesion.estado != EstadoSesionEnVivo.EN_CURSO:
        raise SesionNoEnCurso(sesion.id)


def rechazar_si_cancelada(sesion: ActividadEvaluativaEnVivo) -> None:
    """Levanta `SesionYaCancelada` si la sesión fue cancelada (`US-ADJ-58`)."""
    if sesion.estado == EstadoSesionEnVivo.CANCELADA:
        raise SesionYaCancelada(sesion.id)


def _validar_para_cancelar(sesion: ActividadEvaluativaEnVivo) -> None:
    """Rechaza cancelar si ya estaba `Cancelada` o si ya no está `EnEspera` (INV-AEV-10)."""
    rechazar_si_cancelada(sesion)
    if sesion.estado != EstadoSesionEnVivo.EN_ESPERA:
        raise SesionYaIniciada(sesion.id)


def _validar_para_responder(
    sesion: ActividadEvaluativaEnVivo, pregunta_id: UUID, ahora: datetime
) -> float:
    """Aplica las reglas de `validar_para_responder`.

    Las reglas del agregado viven como funciones del módulo (`_validar_para_*`) y los métodos
    públicos delegan en ellas: es el estilo de este BC y se mantiene a propósito (`US-12.2.6`).
    """
    if sesion.estado != EstadoSesionEnVivo.EN_CURSO:
        raise SesionNoEnCurso(sesion.id)
    if sesion.pregunta_actual().pregunta_id != pregunta_id:
        raise PreguntaNoActual(sesion.id, pregunta_id)
    if sesion.pregunta_actual_cerrada:
        raise PreguntaYaCerrada(sesion.id)
    if not sesion.opciones_mostradas or sesion.opciones_mostradas_en is None:
        raise OpcionesNoMostradasTodavia(sesion.id)
    tiempo = (ahora - sesion.opciones_mostradas_en).total_seconds()
    if tiempo > sesion.tiempo_limite_por_pregunta_segundos:
        raise TiempoAgotado(sesion.id, tiempo)
    return tiempo


def _desde_creacion(evento: SesionEnVivoCreada) -> ActividadEvaluativaEnVivo:
    """Estado inicial que fija el primer evento del stream."""
    return ActividadEvaluativaEnVivo(
        id=evento.sesion_id,
        comision_id=evento.comision_id,
        materia_id=evento.materia_id,
        preguntas=evento.preguntas,
        tiempo_limite_por_pregunta_segundos=evento.tiempo_limite_por_pregunta_segundos,
        unidad_tematica=evento.unidad_tematica,
        tema=evento.tema,
    )


def _pasar_a_pregunta(sesion: ActividadEvaluativaEnVivo, indice: int) -> None:
    """Deja la sesión en el estado inicial de la pregunta `indice`: solo el enunciado."""
    sesion.pregunta_actual_indice = indice
    sesion.opciones_mostradas = False
    sesion.opciones_mostradas_en = None
    sesion.pregunta_actual_cerrada = False


_ESTADO_POR_EVENTO: dict[type, EstadoSesionEnVivo] = {
    SesionEnVivoIniciada: EstadoSesionEnVivo.EN_CURSO,
    SesionEnVivoFinalizada: EstadoSesionEnVivo.FINALIZADA,
    SesionEnVivoCancelada: EstadoSesionEnVivo.CANCELADA,
}


def aplicar_evento(sesion: ActividadEvaluativaEnVivo, evento: EventoDeDominio) -> None:
    """Cambia el estado según el evento: la usan las operaciones al emitir y `reconstruir`."""
    sesion.estado = _ESTADO_POR_EVENTO.get(type(evento), sesion.estado)
    if isinstance(evento, SesionEnVivoIniciada | SiguientePreguntaPresentada):
        _pasar_a_pregunta(sesion, evento.pregunta_actual_indice)
    elif isinstance(evento, OpcionesEnVivoMostradas):
        sesion.opciones_mostradas = True
        sesion.opciones_mostradas_en = evento.ocurrido_en
    elif isinstance(evento, PreguntaEnVivoCerrada):
        sesion.pregunta_actual_cerrada = True
