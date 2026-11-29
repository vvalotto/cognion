"""Caso de uso: el Docente avanza a la siguiente pregunta de la sesión en vivo (US-6.2.6, RF-09)."""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo import (
    ActividadEvaluativaEnVivo,
)
from src.actividad_evaluativa.entities.conduccion_de_pregunta import ConduccionDePregunta
from src.actividad_evaluativa.entities.errors import (
    ComisionNoAutorizada,
    ConcurrenciaOptimistaError,
    PreguntaActualNoCerrada,
)
from src.actividad_evaluativa.entities.ports.canal_tiempo_real_port import CanalTiempoRealPort
from src.actividad_evaluativa.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.actividad_evaluativa.entities.ports.pregunta_consulta_port import PreguntaConsultaPort
from src.actividad_evaluativa.use_cases.pregunta_presentada import (
    mensaje_pregunta_presentada,
    tipo_de_pregunta,
)
from src.actividad_evaluativa.use_cases.sesiones_en_vivo import SesionesEnVivo
from src.shared.entities.ports.reloj import Reloj


class AvanzarSiguientePreguntaUseCase:
    """Orquesta el avance: validación, persistencia y broadcast del nuevo enunciado."""

    def __init__(
        self,
        sesiones: SesionesEnVivo,
        pregunta_consulta: PreguntaConsultaPort,
        canal: CanalTiempoRealPort,
        comision_consulta: ComisionConsultaPort,
        reloj: Reloj,
    ) -> None:
        """Recibe el acceso a las sesiones, la consulta de preguntas de Banco, el canal y Comisión."""
        self._sesiones = sesiones
        self._pregunta_consulta = pregunta_consulta
        self._canal = canal
        self._comision_consulta = comision_consulta
        self._reloj = reloj

    async def execute(
        self, sesion_id: UUID, docente_id: UUID | None = None
    ) -> ActividadEvaluativaEnVivo:
        """Avanza a la siguiente pregunta y publica su enunciado a todos los conectados.

        Levanta `SesionNoExiste`, `ComisionNoAutorizada` (403) si `docente_id` no está
        asignado a la Comisión de la sesión (`US-ADJ-57`; `None` = Administrador, sin
        chequeo), `SesionNoEnCurso`, `PreguntaActualNoCerrada` o `NoQuedanPreguntas`. Dos
        avances concurrentes: el segundo choca con el chequeo optimista y se traduce a
        `PreguntaActualNoCerrada` (el primero ya dejó la pregunta nueva sin cerrar). Publica
        recién después de persistir; el canal es best-effort.
        """
        sesion, version = await self._sesiones.cargar(sesion_id)
        if docente_id is not None and not await self._comision_consulta.esta_asignado_a_comision(
            docente_id, sesion.comision_id
        ):
            raise ComisionNoAutorizada(sesion.comision_id)

        conduccion = ConduccionDePregunta(sesion)
        conduccion.validar_para_avanzar()

        contenido = await self._pregunta_consulta.obtener_contenido(
            conduccion.siguiente_pregunta().pregunta_id
        )
        evento = conduccion.avanzar(
            contenido.texto, tipo_de_pregunta(contenido), self._reloj.ahora()
        )

        try:
            await self._sesiones.guardar(sesion_id, version, evento)
        except ConcurrenciaOptimistaError as exc:
            raise PreguntaActualNoCerrada(sesion_id) from exc

        await self._canal.publicar(sesion_id, mensaje_pregunta_presentada(evento))
        return sesion
