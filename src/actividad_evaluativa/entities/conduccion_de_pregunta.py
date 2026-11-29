"""Conducción de la pregunta actual de una sesión en vivo (`US-12.3.2`, `ADR-002`).

Responsabilidad separada del agregado `ActividadEvaluativaEnVivo`: iniciar, avanzar, mostrar las opciones y
cerrar. Cada operación valida, emite su evento y lo aplica a la sesión con la misma función que la reconstruye.
"""

from __future__ import annotations

from datetime import datetime

from src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo import (
    ActividadEvaluativaEnVivo,
    EstadoSesionEnVivo,
    aplicar_evento,
    rechazar_si_cancelada,
)
from src.actividad_evaluativa.entities.errors import (
    NoQuedanPreguntas,
    OpcionesNoMostradasTodavia,
    OpcionesYaMostradas,
    PreguntaActualNoCerrada,
    PreguntaYaCerrada,
    SesionNoEnCurso,
    SesionYaIniciada,
)
from src.actividad_evaluativa.entities.eventos_en_vivo import (
    OpcionesEnVivoMostradas,
    PreguntaEnVivoCerrada,
    SesionEnVivoIniciada,
    SiguientePreguntaPresentada,
)
from src.actividad_evaluativa.entities.pregunta_asignada import PreguntaAsignada


class ConduccionDePregunta:
    """Opera la pregunta actual de una sesión.

    Presentar una pregunta necesita su enunciado, que vive en Banco de Preguntas: por eso `validar_para_*` y
    `pregunta_a_presentar_*` no cambian el estado, y la operación se llama recién con el contenido en la mano.
    """

    def __init__(self, sesion: ActividadEvaluativaEnVivo) -> None:
        """Recibe la sesión a conducir."""
        self._sesion = sesion

    def validar_para_iniciar(self) -> None:
        """Rechaza con `SesionYaCancelada` o `SesionYaIniciada` si ya no está `EnEspera`.

        INV-AEV-11 (al menos un participante) no se valida acá: las participaciones viven en
        `ParticipacionEnVivo`, las consulta el caso de uso.
        """
        _validar_para_iniciar(self._sesion)

    def pregunta_a_presentar_al_iniciar(self) -> PreguntaAsignada:
        """La primera pregunta del set."""
        return self._sesion.preguntas[0]

    def iniciar(self, enunciado: str, tipo: str, ahora: datetime) -> SesionEnVivoIniciada:
        """Pasa la sesión a `EnCurso` presentando la primera pregunta, sin opciones."""
        self.validar_para_iniciar()
        evento = SesionEnVivoIniciada(
            sesion_id=self._sesion.id,
            pregunta_actual_indice=0,
            pregunta_id=self.pregunta_a_presentar_al_iniciar().pregunta_id,
            enunciado=enunciado,
            tipo=tipo,
            ocurrido_en=ahora,
        )
        aplicar_evento(self._sesion, evento)
        return evento

    def validar_para_avanzar(self) -> None:
        """Rechaza con `SesionNoEnCurso`, `PreguntaActualNoCerrada` (INV-AEV-03) o `NoQuedanPreguntas`."""
        _validar_para_avanzar(self._sesion)

    def siguiente_pregunta(self) -> PreguntaAsignada:
        """La pregunta que sigue a la actual; solo válido si `validar_para_avanzar` no rechazó."""
        return self._sesion.preguntas[(self._sesion.pregunta_actual_indice or 0) + 1]

    def avanzar(self, enunciado: str, tipo: str, ahora: datetime) -> SiguientePreguntaPresentada:
        """Pasa a la siguiente pregunta, con las opciones ocultas y sin cerrar (`US-6.2.6`)."""
        self.validar_para_avanzar()
        evento = SiguientePreguntaPresentada(
            sesion_id=self._sesion.id,
            pregunta_actual_indice=(self._sesion.pregunta_actual_indice or 0) + 1,
            pregunta_id=self.siguiente_pregunta().pregunta_id,
            enunciado=enunciado,
            tipo=tipo,
            ocurrido_en=ahora,
        )
        aplicar_evento(self._sesion, evento)
        return evento

    def validar_para_mostrar_opciones(self) -> None:
        """Rechaza con `SesionNoEnCurso` u `OpcionesYaMostradas` (INV-AEV-09)."""
        _validar_para_mostrar_opciones(self._sesion)

    def mostrar_opciones(
        self, opciones: list[str] | None, ahora: datetime
    ) -> OpcionesEnVivoMostradas:
        """Revela las opciones de la pregunta actual y arranca el temporizador (`US-6.2.2`)."""
        self.validar_para_mostrar_opciones()
        evento = OpcionesEnVivoMostradas(
            sesion_id=self._sesion.id,
            pregunta_actual_indice=self._sesion.pregunta_actual_indice or 0,
            pregunta_id=self._sesion.pregunta_actual().pregunta_id,
            opciones=opciones,
            ocurrido_en=ahora,
        )
        aplicar_evento(self._sesion, evento)
        return evento

    def cerrar_pregunta(self, ahora: datetime) -> PreguntaEnVivoCerrada:
        """Deja de aceptar respuestas (`US-6.2.5`). El cierre es manual, aparte de `TiempoAgotado`.

        Levanta `SesionNoEnCurso`, `OpcionesNoMostradasTodavia` (INV-AEV-09) o `PreguntaYaCerrada`.
        """
        sesion = self._sesion
        _validar_para_cerrar(sesion)
        evento = PreguntaEnVivoCerrada(
            sesion_id=sesion.id,
            pregunta_actual_indice=sesion.pregunta_actual_indice or 0,
            pregunta_id=sesion.pregunta_actual().pregunta_id,
            ocurrido_en=ahora,
        )
        aplicar_evento(sesion, evento)
        return evento


def _validar_para_iniciar(sesion: ActividadEvaluativaEnVivo) -> None:
    """Reglas de `iniciar`.

    Las reglas viven como funciones del módulo (`_validar_para_*`), el mismo estilo que tenían en el
    agregado y que `US-12.2.6` mantuvo a propósito.
    """
    rechazar_si_cancelada(sesion)
    if sesion.estado != EstadoSesionEnVivo.EN_ESPERA:
        raise SesionYaIniciada(sesion.id)


def _validar_para_avanzar(sesion: ActividadEvaluativaEnVivo) -> None:
    """Rechaza avanzar si no está `EnCurso`, la pregunta no se cerró o era la última."""
    if sesion.estado != EstadoSesionEnVivo.EN_CURSO:
        raise SesionNoEnCurso(sesion.id)
    if not sesion.pregunta_actual_cerrada:
        raise PreguntaActualNoCerrada(sesion.id)
    if (sesion.pregunta_actual_indice or 0) + 1 >= len(sesion.preguntas):
        raise NoQuedanPreguntas(sesion.id)


def _validar_para_mostrar_opciones(sesion: ActividadEvaluativaEnVivo) -> None:
    """Rechaza si la sesión no está `EnCurso` o si las opciones ya se mostraron (INV-AEV-09)."""
    if sesion.estado != EstadoSesionEnVivo.EN_CURSO:
        raise SesionNoEnCurso(sesion.id)
    if sesion.opciones_mostradas:
        raise OpcionesYaMostradas(sesion.id)


def _validar_para_cerrar(sesion: ActividadEvaluativaEnVivo) -> None:
    """Rechaza el cierre si la sesión no está `EnCurso`, sin opciones mostradas o ya cerrada."""
    if sesion.estado != EstadoSesionEnVivo.EN_CURSO:
        raise SesionNoEnCurso(sesion.id)
    if not sesion.opciones_mostradas:
        raise OpcionesNoMostradasTodavia(sesion.id)
    if sesion.pregunta_actual_cerrada:
        raise PreguntaYaCerrada(sesion.id)
