"""Caso de uso: el Docente inicia una sesión en vivo (US-6.1.4, RF-08)."""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo import (
    ActividadEvaluativaEnVivo,
)
from src.actividad_evaluativa.entities.conduccion_de_pregunta import ConduccionDePregunta
from src.actividad_evaluativa.entities.errors import (
    ConcurrenciaOptimistaError,
    SesionYaIniciada,
    SinParticipantes,
)
from src.actividad_evaluativa.entities.eventos_en_vivo import SesionEnVivoIniciada
from src.actividad_evaluativa.entities.ports.canal_tiempo_real_port import CanalTiempoRealPort
from src.actividad_evaluativa.entities.ports.participantes_sesion_query_port import (
    ParticipantesSesionQueryPort,
)
from src.actividad_evaluativa.entities.ports.pregunta_consulta_port import PreguntaConsultaPort
from src.actividad_evaluativa.use_cases.pregunta_presentada import (
    mensaje_pregunta_presentada,
)
from src.actividad_evaluativa.use_cases.sesiones_en_vivo import SesionesEnVivo
from src.actividad_evaluativa.use_cases.verificar_autorizacion_comision import (
    VerificarAutorizacionComisionService,
)
from src.shared.entities.ports.reloj import Reloj


class IniciarSesionEnVivoUseCase:
    """Orquesta el inicio de la sesión: transición a `EnCurso`, persistencia y broadcast."""

    def __init__(
        self,
        sesiones: SesionesEnVivo,
        pregunta_consulta: PreguntaConsultaPort,
        canal: CanalTiempoRealPort,
        participantes: ParticipantesSesionQueryPort,
        autorizacion: VerificarAutorizacionComisionService,
        reloj: Reloj,
    ) -> None:
        """Recibe el acceso a las sesiones, las consultas de preguntas/participantes y el canal.

        Recibe también el servicio de autorización por Comisión.
        """
        self._sesiones = sesiones
        self._pregunta_consulta = pregunta_consulta
        self._canal = canal
        self._participantes = participantes
        self._autorizacion = autorizacion
        self._reloj = reloj

    async def execute(
        self, sesion_id: UUID, docente_id: UUID | None = None
    ) -> ActividadEvaluativaEnVivo:
        """Inicia la sesión y publica el enunciado de la primera pregunta a todos los conectados.

        Levanta `SesionNoExiste` si `sesion_id` no tiene stream, `ComisionCerrada` (422) si su
        comisión está cerrada (`US-MF-04a`), `ComisionNoAutorizada` (403)
        si `docente_id` no está asignado a la Comisión de la sesión (`US-ADJ-57`; `None` =
        Administrador, sin chequeo), y `SesionYaIniciada` si ya no está `EnEspera` — incluida
        la carrera de dos inicios simultáneos, que el chequeo optimista del event store
        resuelve dejando ganar a uno solo. Levanta además `SesionYaCancelada` si fue cancelada
        y `SinParticipantes` si no hay ningún Estudiante unido (INV-AEV-11, `US-ADJ-58`). El
        `tipo` de la pregunta se deriva de `opciones` (`None` = Verdadero/Falso, ver
        `ContenidoPregunta`); las opciones no viajan ni se persisten: las revela
        `MostrarOpcionesDeLaPregunta` (Iteración 2).

        Publica recién después de persistir; el canal es best-effort, así que un fallo de
        broadcast no revierte el inicio.
        """
        sesion, version = await self._sesiones.cargar(sesion_id)
        await self._autorizacion.verificar_comision(docente_id, sesion.comision_id)
        await self._autorizacion.verificar_abierta(sesion.comision_id)

        conduccion = ConduccionDePregunta(sesion)
        conduccion.validar_para_iniciar()
        if not await self._participantes.listar(sesion_id):
            raise SinParticipantes(sesion_id)

        contenido = await self._pregunta_consulta.obtener_contenido(
            conduccion.pregunta_a_presentar_al_iniciar().pregunta_id
        )
        evento = conduccion.iniciar(contenido.texto, contenido.tipo, self._reloj.ahora())

        await self._persistir_inicio(version, evento)

        await self._canal.publicar(sesion_id, mensaje_pregunta_presentada(evento))
        return sesion

    async def _persistir_inicio(self, version: int, evento: SesionEnVivoIniciada) -> None:
        """Guarda `SesionEnVivoIniciada`, traduciendo la carrera de dos inicios."""
        try:
            await self._sesiones.guardar(evento.sesion_id, version, evento)
        except ConcurrenciaOptimistaError as exc:
            # Otro inicio concurrente ganó la carrera de insertar el evento — es exactamente el
            # caso "ya iniciada", no un error de infraestructura.
            raise SesionYaIniciada(evento.sesion_id) from exc
