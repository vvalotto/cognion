"""Caso de uso: el Docente cierra la pregunta actual de la sesión en vivo (US-6.2.5, RF-09)."""

from __future__ import annotations

from dataclasses import replace
from typing import Any
from uuid import UUID

from src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo import (
    ActividadEvaluativaEnVivo,
)
from src.actividad_evaluativa.entities.conduccion_de_pregunta import ConduccionDePregunta
from src.actividad_evaluativa.entities.errors import (
    ConcurrenciaOptimistaError,
    PreguntaYaCerrada,
    SesionNoExiste,
)
from src.actividad_evaluativa.entities.eventos_en_vivo import PreguntaEnVivoCerrada
from src.actividad_evaluativa.entities.eventos_registro import historia, para_almacenar
from src.actividad_evaluativa.entities.ports.canal_tiempo_real_port import CanalTiempoRealPort
from src.actividad_evaluativa.entities.ports.estudiante_consulta_port import (
    EstudianteConsultaPort,
)
from src.actividad_evaluativa.entities.ports.event_store_port import EventStorePort
from src.actividad_evaluativa.entities.ports.pregunta_consulta_port import (
    DetalleCorreccionPregunta,
    PreguntaConsultaPort,
)
from src.actividad_evaluativa.entities.ports.proyecciones_en_vivo_port import (
    OpcionDistribuida,
    ParticipanteEnRanking,
    ProyeccionesEnVivoQueryPort,
)
from src.actividad_evaluativa.use_cases._resolucion_nombres import resolver_nombres
from src.actividad_evaluativa.use_cases.verificar_autorizacion_comision import (
    VerificarAutorizacionComisionService,
)
from src.shared.entities.ports.reloj import Reloj

AGGREGATE_TYPE_SESION = "ActividadEvaluativaEnVivo"


def _mensaje_cierre(
    evento: PreguntaEnVivoCerrada,
    detalle: DetalleCorreccionPregunta,
    distribucion: list[OpcionDistribuida],
    ranking: list[ParticipanteEnRanking],
) -> dict[str, Any]:
    """Arma el único mensaje de broadcast del cierre: correcta + histograma + ranking (§16)."""
    return {
        "tipo": "pregunta_cerrada",
        "pregunta_actual_indice": evento.pregunta_actual_indice,
        "respuesta_correcta": {
            "contenido": detalle.contenido_correcto,
            "texto": detalle.texto,
            "opciones": detalle.opciones,
        },
        "distribucion": [{"opcion": d.opcion, "cantidad": d.cantidad} for d in distribucion],
        "ranking": [
            {
                "posicion": r.posicion,
                "estudiante_id": str(r.estudiante_id),
                "puntaje_acumulado": r.puntaje_acumulado,
                "nombre": r.nombre,
            }
            for r in ranking
        ],
    }


class CerrarPreguntaActualUseCase:
    """Orquesta el cierre: validación, persistencia y broadcast leyendo los read models."""

    def __init__(
        self,
        event_store: EventStorePort,
        proyecciones: ProyeccionesEnVivoQueryPort,
        pregunta_consulta: PreguntaConsultaPort,
        canal: CanalTiempoRealPort,
        estudiante_consulta: EstudianteConsultaPort,
        autorizacion: VerificarAutorizacionComisionService,
        reloj: Reloj,
    ) -> None:
        """Recibe el event store, las proyecciones, las consultas de Banco/Identidad, el canal.

        Recibe también el servicio de autorización por Comisión.
        """
        self._event_store = event_store
        self._proyecciones = proyecciones
        self._pregunta_consulta = pregunta_consulta
        self._canal = canal
        self._estudiante_consulta = estudiante_consulta
        self._autorizacion = autorizacion
        self._reloj = reloj

    async def execute(
        self, sesion_id: UUID, docente_id: UUID | None = None
    ) -> ActividadEvaluativaEnVivo:
        """Cierra la pregunta actual y transmite el resultado a todos los conectados.

        Levanta `SesionNoExiste`, `ComisionNoAutorizada` (403) si `docente_id` no está
        asignado a la Comisión de la sesión (`US-ADJ-57`; `None` = Administrador, sin
        chequeo), `SesionNoEnCurso`, `OpcionesNoMostradasTodavia` o `PreguntaYaCerrada`
        (incluida la carrera de dos cierres simultáneos, que el chequeo optimista del event
        store resuelve dejando ganar a uno). No calcula nada pesado — lee los read models ya
        acumulados (RNF de rendimiento) y publica recién después de persistir.
        """
        eventos = await self._event_store.load(AGGREGATE_TYPE_SESION, sesion_id)
        if not eventos:
            raise SesionNoExiste(sesion_id)

        sesion = ActividadEvaluativaEnVivo.reconstruir(historia(eventos))
        await self._autorizacion.verificar_comision(docente_id, sesion.comision_id)

        evento = ConduccionDePregunta(sesion).cerrar_pregunta(self._reloj.ahora())

        await self._persistir_cierre(len(eventos), evento)

        detalle = await self._pregunta_consulta.obtener_detalle_correccion(evento.pregunta_id)
        distribucion = await self._proyecciones.distribucion(sesion_id, evento.pregunta_id)
        ranking = await self._proyecciones.ranking(sesion_id)
        nombres = await resolver_nombres(
            self._estudiante_consulta, (r.estudiante_id for r in ranking)
        )
        ranking_con_nombre = [replace(r, nombre=nombres[r.estudiante_id]) for r in ranking]
        await self._canal.publicar(
            sesion_id, _mensaje_cierre(evento, detalle, distribucion, ranking_con_nombre)
        )
        return sesion

    async def _persistir_cierre(self, version: int, evento: PreguntaEnVivoCerrada) -> None:
        """Guarda el evento `PreguntaEnVivoCerrada`, traduciendo la carrera optimista."""
        try:
            await self._event_store.append(
                AGGREGATE_TYPE_SESION, evento.sesion_id, version, [para_almacenar(evento)]
            )
        except ConcurrenciaOptimistaError as exc:
            raise PreguntaYaCerrada(evento.sesion_id) from exc
