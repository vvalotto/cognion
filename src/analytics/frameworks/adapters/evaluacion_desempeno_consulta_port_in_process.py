"""Adapter que implementa `EvaluacionDesempenoConsultaPort` leyendo el event store ajeno.

Único punto de Analytics que importa código de otro BC — consulta directamente `EventoModel`
de `src.actividad_evaluativa.frameworks.db.models`, no invoca ningún Use Case de esa BC
(decisión documentada en `docs/specs/inc4/US-4.1.1.md` §Contexto del dominio: no existe ahí un
Use Case con esta responsabilidad, y crearlo solo para Analytics ensancharía un BC ajeno).
Agrupa los eventos en memoria, sin proyección sincronizada, y pide a la base solo los de lo que se
consulta (`ADR-032`). Mismo criterio que
`SQLAlchemyEvaluacionActivaQueryRepository` (`US-3.2.4`). `listar_actividades_abiertas`
(`US-ADJ-44`) extiende la excepción a una segunda clase: reusa
`ActividadEvaluativaPeriodoAbierto.reconstruir()` (entidad pura de `entities/`, sin ORM) en vez
de reimplementar su replay evento por evento — evita duplicar `_aplicar_evento` de ese
aggregate y el riesgo de que diverja si gana un evento nuevo.
"""

from __future__ import annotations

from datetime import UTC, datetime
from itertools import groupby
from typing import Any
from uuid import UUID

from sqlalchemy import ColumnElement, Select, String, cast, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
    es_de_comision,
    esta_terminada,
)
from src.actividad_evaluativa.entities.evaluacion import EstadoEvaluacion, Evaluacion
from src.actividad_evaluativa.entities.eventos_registro import historia
from src.actividad_evaluativa.entities.ports.event_store_port import EventoAlmacenado
from src.actividad_evaluativa.frameworks.db.models import EventoModel
from src.analytics.entities.ports.actividades_de_comision_consulta_port import (
    ActividadDeComision,
)
from src.analytics.entities.ports.evaluacion_desempeno_consulta_port import (
    ActividadResumen,
    EvaluacionDesempenoConsultaPort,
    EvaluacionDesempenoResumen,
    NombreDeActividad,
    RespuestaVigente,
)

AGGREGATE_TYPE_EVALUACION = "Evaluacion"
AGGREGATE_TYPE_ACTIVIDAD = "ActividadEvaluativaPeriodoAbierto"
EVENT_TYPE_INICIADA = "EvaluacionIniciada"
EVENT_TYPE_ACTIVIDAD_ELIMINADA = "ActividadEvaluativaEliminada"
EVENT_TYPE_FINALIZADA = "EvaluacionFinalizada"
EVENT_TYPE_RESPUESTA = "RespuestaRegistrada"
_ESTADO_A_TEXTO = {
    EstadoEvaluacion.EN_CURSO: "en_curso",
    EstadoEvaluacion.SUSPENDIDA: "suspendida",
    EstadoEvaluacion.FINALIZADA: "finalizada",
}


class EvaluacionDesempenoConsultaPortInProcess(EvaluacionDesempenoConsultaPort):
    """Deriva el desempeño de cada `Evaluacion` finalizada agrupando `events` en memoria."""

    def __init__(self, session: AsyncSession, comisiones: frozenset[UUID] | None = None) -> None:
        """Recibe la sesión compartida con el event store y, opcional, a qué comisiones se acota."""
        self._session = session
        self._comisiones = comisiones

    def acotado_a(self, comisiones: frozenset[UUID] | None) -> EvaluacionDesempenoConsultaPort:
        """Ver `EvaluacionDesempenoConsultaPort.acotado_a`."""
        return EvaluacionDesempenoConsultaPortInProcess(self._session, comisiones)

    async def listar_evaluaciones_finalizadas(
        self,
        estudiante_ids: list[UUID],
        materia_id: UUID | None,
    ) -> list[EvaluacionDesempenoResumen]:
        """Ver `EvaluacionDesempenoConsultaPort.listar_evaluaciones_finalizadas`."""
        if not estudiante_ids:
            return []
        eventos_evaluacion = await _streams_evaluacion(
            self._session, _de_estudiantes(estudiante_ids)
        )
        if not eventos_evaluacion:
            return []

        actividad_ids = {_actividad_de(eventos) for eventos in eventos_evaluacion}
        materia_por_actividad = await _materia_por_actividad(
            self._session, actividad_ids, self._comisiones
        )
        return _resumenes_filtrados(eventos_evaluacion, materia_por_actividad, materia_id)

    async def listar_respuestas_vigentes_de_materia(
        self,
        materia_id: UUID,
        estudiante_ids: list[UUID] | None,
    ) -> list[RespuestaVigente]:
        """Ver `EvaluacionDesempenoConsultaPort.listar_respuestas_vigentes_de_materia`."""
        if estudiante_ids is not None and not estudiante_ids:
            return []
        acotadas_por = (
            _de_actividades_de_materia(materia_id)
            if estudiante_ids is None
            else _de_estudiantes(estudiante_ids)
        )
        streams = await _streams_evaluacion(self._session, acotadas_por)
        if not streams:
            return []

        actividad_ids = {_actividad_de(eventos) for eventos in streams}
        materia_por_actividad = await _materia_por_actividad(
            self._session, actividad_ids, self._comisiones
        )
        return _respuestas_de_la_materia(streams, materia_id, materia_por_actividad)

    async def listar_actividades_abiertas(self, materia_id: UUID, comision_id: UUID) -> list[UUID]:
        """Ver `EvaluacionDesempenoConsultaPort.listar_actividades_abiertas`."""
        streams = await _streams_actividad_de_materia(self._session, materia_id)
        ahora = datetime.now(UTC)
        return [
            actividad.id
            for actividad in (
                ActividadEvaluativaPeriodoAbierto.reconstruir(historia(eventos))
                for eventos in streams
            )
            if _actividad_abierta_y_visible(actividad, comision_id, ahora)
        ]

    async def obtener_titulos_actividades(self, actividad_ids: list[UUID]) -> dict[UUID, str]:
        """Ver `EvaluacionDesempenoConsultaPort.obtener_titulos_actividades`."""
        if not actividad_ids:
            return {}
        streams = await _streams_de_actividades(self._session, set(actividad_ids))
        return {
            actividad.id: actividad.titulo
            for actividad in (
                ActividadEvaluativaPeriodoAbierto.reconstruir(historia(eventos))
                for eventos in streams
            )
        }

    async def obtener_nombres_de_actividades(
        self, actividad_ids: list[UUID]
    ) -> dict[UUID, NombreDeActividad]:
        """Ver `EvaluacionDesempenoConsultaPort.obtener_nombres_de_actividades`."""
        return await _nombres_de_actividades(self._session, actividad_ids)

    async def obtener_actividad_resumen(self, actividad_id: UUID) -> ActividadResumen | None:
        """Ver `EvaluacionDesempenoConsultaPort.obtener_actividad_resumen`."""
        streams = await _streams_de_actividades(self._session, {actividad_id})
        if not streams:
            return None
        actividad = ActividadEvaluativaPeriodoAbierto.reconstruir(historia(streams[0]))
        return ActividadResumen(
            materia_id=actividad.materia_id, comisiones_ids=actividad.comisiones_ids
        )

    async def listar_estados_de_actividad(
        self, actividad_id: UUID, estudiante_ids: list[UUID]
    ) -> dict[UUID, str]:
        """Ver `EvaluacionDesempenoConsultaPort.listar_estados_de_actividad`."""
        streams = await _streams_evaluacion(self._session, _de_actividad(actividad_id))
        estudiante_ids_str = {str(estudiante_id) for estudiante_id in estudiante_ids}
        return _estados_por_estudiante(streams, estudiante_ids_str)


async def _streams_evaluacion(
    session: AsyncSession, primer_evento: ColumnElement[bool]
) -> list[list[EventoModel]]:
    """Streams de `Evaluacion` cuyo primer evento cumple `primer_evento`, ordenados por dentro.

    La condición se resuelve en la base, en la misma sentencia (`ADR-032`): solo viajan los
    eventos de las evaluaciones consultadas. Función de módulo (no método) — mismo criterio de
    WMC que el resto de este archivo.
    """
    elegidas = select(EventoModel.aggregate_id).where(
        EventoModel.aggregate_type == AGGREGATE_TYPE_EVALUACION,
        EventoModel.sequence_number == 1,
        EventoModel.event_type == EVENT_TYPE_INICIADA,
        primer_evento,
    )
    resultado = await session.execute(
        select(EventoModel)
        .where(
            EventoModel.aggregate_type == AGGREGATE_TYPE_EVALUACION,
            EventoModel.aggregate_id.in_(elegidas),
        )
        .order_by(EventoModel.aggregate_id, EventoModel.sequence_number)
    )
    modelos = resultado.scalars().all()
    return [list(grupo) for _, grupo in groupby(modelos, key=lambda modelo: modelo.aggregate_id)]


def _de_estudiantes(estudiante_ids: list[UUID]) -> ColumnElement[bool]:
    """Condición sobre `EvaluacionIniciada`: es de uno de esos estudiantes."""
    condicion: ColumnElement[bool] = EventoModel.payload["estudiante_id"].astext.in_(
        [str(i) for i in estudiante_ids]
    )
    return condicion


def _de_actividad(actividad_id: UUID) -> ColumnElement[bool]:
    """Condición sobre `EvaluacionIniciada`: es de esa actividad."""
    condicion: ColumnElement[bool] = EventoModel.payload["actividad_id"].astext == str(actividad_id)
    return condicion


def _de_actividades_de_materia(materia_id: UUID) -> ColumnElement[bool]:
    """Condición sobre `EvaluacionIniciada`: su actividad es de esa materia."""
    condicion: ColumnElement[bool] = EventoModel.payload["actividad_id"].astext.in_(
        _ids_de_actividades(materia_id, como_texto=True)
    )
    return condicion


def _actividad_de(eventos: list[EventoModel]) -> UUID:
    """La actividad de un stream de `Evaluacion`, según su primer evento."""
    return UUID(eventos[0].payload["actividad_id"])


def _estados_por_estudiante(
    streams: list[list[EventoModel]], estudiante_ids_str: set[str]
) -> dict[UUID, str]:
    """Estado de la `Evaluacion` de cada estudiante en la actividad consultada (US-ADJ-47).

    Función de módulo (no método) — mismo criterio de WMC que el resto de este archivo. Reusa
    `Evaluacion.reconstruir()` en vez de reimplementar el dispatch por `event_type`.
    """
    resultado: dict[UUID, str] = {}
    for eventos in streams:
        if eventos[0].payload["estudiante_id"] not in estudiante_ids_str:
            continue
        evaluacion = Evaluacion.reconstruir(
            historia([a_evento_almacenado(evento) for evento in eventos])
        )
        resultado[evaluacion.estudiante_id] = _ESTADO_A_TEXTO[evaluacion.estado]
    return resultado


async def _materia_por_actividad(
    session: AsyncSession,
    actividad_ids: set[UUID],
    comisiones: frozenset[UUID] | None = None,
) -> dict[UUID, UUID]:
    """Resuelve `materia_id` de cada actividad vigente, reconstruyendo su stream.

    Una actividad eliminada no figura en el resultado (`US-MF-02`). Con `comisiones`, tampoco
    figura la que no está dirigida a ninguna de ellas (`US-13.1.2`): es lo que decide para qué
    comisión cuenta lo rendido. Se reconstruye porque las comisiones de una actividad se pueden
    modificar. Función de módulo (no método) — mismo criterio de WMC que el resto de este archivo.
    """
    if not actividad_ids:
        return {}
    actividades = [
        ActividadEvaluativaPeriodoAbierto.reconstruir(historia(eventos))
        for eventos in await _streams_de_actividades(session, actividad_ids)
    ]
    return {
        actividad.id: actividad.materia_id
        for actividad in actividades
        if comisiones is None or actividad.comisiones_ids & comisiones
    }


def _resumenes_filtrados(
    eventos_evaluacion: list[list[EventoModel]],
    materia_por_actividad: dict[UUID, UUID],
    materia_id: UUID | None,
) -> list[EvaluacionDesempenoResumen]:
    """Deriva el resumen de cada stream y descarta los que no finalizaron o no matchean materia.

    Función de módulo (no método) — mismo criterio de WMC que el resto de este archivo.
    """
    resumenes = []
    for eventos in eventos_evaluacion:
        resumen = _resumen_de_stream(eventos, materia_por_actividad)
        if resumen is None:
            continue
        if materia_id is not None and resumen.materia_id != materia_id:
            continue
        resumenes.append(resumen)
    return resumenes


def _resumen_de_stream(
    eventos: list[EventoModel], materia_por_actividad: dict[UUID, UUID]
) -> EvaluacionDesempenoResumen | None:
    """Resumen de un stream de los estudiantes consultados.

    `None` si no finalizó o si su actividad fue eliminada.

    Función de módulo (no método) — no depende de estado de la instancia, mismo criterio que
    `_stream_califica_para_materia`/`_respuestas_vigentes_de_stream` (mantener el WMC de
    `EvaluacionDesempenoConsultaPortInProcess` bajo el umbral de `DesignReviewer`).
    """
    evento_finalizada = next(
        (evento for evento in eventos if evento.event_type == EVENT_TYPE_FINALIZADA), None
    )
    if evento_finalizada is None or _actividad_de(eventos) not in materia_por_actividad:
        return None

    primero = eventos[0]
    actividad_id = _actividad_de(eventos)
    respuestas = _respuestas_vigentes_de_stream(eventos)
    correctas = sum(1 for respuesta in respuestas if respuesta.es_correcta)
    incorrectas = len(respuestas) - correctas

    return EvaluacionDesempenoResumen(
        evaluacion_id=primero.aggregate_id,
        estudiante_id=UUID(primero.payload["estudiante_id"]),
        actividad_id=actividad_id,
        materia_id=materia_por_actividad[actividad_id],
        finalizada_en=evento_finalizada.occurred_at,
        cantidad_correctas=correctas,
        cantidad_incorrectas=incorrectas,
        cantidad_asignadas=len(_preguntas_asignadas(eventos)),
    )


def _respuestas_de_la_materia(
    streams: list[list[EventoModel]],
    materia_id: UUID,
    materia_por_actividad: dict[UUID, UUID],
) -> list[RespuestaVigente]:
    """Respuestas vigentes de los streams que califican para la materia."""
    respuestas: list[RespuestaVigente] = []
    for eventos in streams:
        if _stream_califica_para_materia(eventos, materia_id, materia_por_actividad):
            respuestas.extend(_respuestas_vigentes_de_stream(eventos))
    return respuestas


def _stream_califica_para_materia(
    eventos: list[EventoModel],
    materia_id: UUID,
    materia_por_actividad: dict[UUID, UUID],
) -> bool:
    """Filtro de `listar_respuestas_vigentes_de_materia`: de la materia y finalizada."""
    actividad_id = _actividad_de(eventos)
    if materia_por_actividad.get(actividad_id) != materia_id:
        return False
    return any(evento.event_type == EVENT_TYPE_FINALIZADA for evento in eventos)


def _preguntas_asignadas(eventos: list[EventoModel]) -> list[dict[str, Any]]:
    """Las preguntas que se le asignaron al iniciar (`EvaluacionIniciada`), una lectura sola."""
    asignadas: list[dict[str, Any]] = eventos[0].payload.get("preguntas_asignadas", [])
    return asignadas


def _respuestas_vigentes_de_stream(eventos: list[EventoModel]) -> list[RespuestaVigente]:
    """Quedándose con la última `RespuestaRegistrada` por pregunta (INV-AE-09, respuesta vigente).

    Una pregunta asignada que nunca se respondió figura como **incorrecta**: es el mismo criterio
    que la nota final, y lo comparten todos los informes (`US-RT-10`, `ANA-PR-02`).

    `eventos` ya viene ordenado por `sequence_number` ascendente — el último evento visto para
    cada `pregunta_id` es siempre el más reciente. `estudiante_id` se resuelve del primer evento
    del stream (`EvaluacionIniciada`), constante para todo el stream.
    """
    estudiante_id = UUID(eventos[0].payload["estudiante_id"])
    es_correcta_por_pregunta: dict[str, bool] = {}
    for asignada in _preguntas_asignadas(eventos):
        if "pregunta_id" in asignada:
            es_correcta_por_pregunta[asignada["pregunta_id"]] = False
    for evento in eventos:
        if evento.event_type != EVENT_TYPE_RESPUESTA:
            continue
        es_correcta_por_pregunta[evento.payload["pregunta_id"]] = evento.payload["es_correcta"]

    return [
        RespuestaVigente(
            pregunta_id=UUID(pregunta_id), estudiante_id=estudiante_id, es_correcta=es_correcta
        )
        for pregunta_id, es_correcta in es_correcta_por_pregunta.items()
    ]


def _ids_de_actividades(materia_id: UUID, como_texto: bool = False) -> Select[Any]:
    """Subconsulta: las actividades de una materia, según su primer evento.

    `materia_id` no cambia después de creada la actividad. `como_texto` sirve para comparar con
    la clave `actividad_id` del `payload` de una evaluación.
    """
    columna = cast(EventoModel.aggregate_id, String) if como_texto else EventoModel.aggregate_id
    return select(columna).where(
        EventoModel.aggregate_type == AGGREGATE_TYPE_ACTIVIDAD,
        EventoModel.sequence_number == 1,
        EventoModel.payload["materia_id"].astext == str(materia_id),
    )


async def _streams_actividad_de_materia(
    session: AsyncSession, materia_id: UUID
) -> list[list[EventoAlmacenado]]:
    """Streams completos de `ActividadEvaluativaPeriodoAbierto` de una materia.

    Función de módulo (no método) — mismo criterio que `_resumen_de_stream`/
    `_stream_califica_para_materia` para mantener el WMC de
    `EvaluacionDesempenoConsultaPortInProcess` bajo el umbral de `DesignReviewer`.
    """
    resultado = await session.execute(
        select(EventoModel)
        .where(
            EventoModel.aggregate_type == AGGREGATE_TYPE_ACTIVIDAD,
            EventoModel.aggregate_id.in_(_ids_de_actividades(materia_id)),
        )
        .order_by(EventoModel.aggregate_id, EventoModel.sequence_number)
    )
    return _streams_vigentes(list(resultado.scalars().all()))


async def _nombres_de_actividades(
    session: AsyncSession, actividad_ids: list[UUID]
) -> dict[UUID, NombreDeActividad]:
    """Título y apertura de cada actividad, reconstruidas desde su stream (`US-13.2.4`)."""
    if not actividad_ids:
        return {}
    streams = await _streams_de_actividades(session, set(actividad_ids))
    actividades = (
        ActividadEvaluativaPeriodoAbierto.reconstruir(historia(eventos)) for eventos in streams
    )
    return {a.id: NombreDeActividad(a.titulo, a.fecha_apertura) for a in actividades}


async def _streams_de_actividades(
    session: AsyncSession, actividad_ids: set[UUID]
) -> list[list[EventoAlmacenado]]:
    """Streams completos de `ActividadEvaluativaPeriodoAbierto` por id exacto (`US-ADJ-45`).

    A diferencia de `streams_actividad_de_materia` (filtra por `materia_id`, sin conocer los
    ids de antemano), acá ya se conocen los `actividad_id` exactos desde los resúmenes de
    evaluación — resolver por `aggregate_id.in_(...)` es más preciso y liviano.
    """
    resultado = await session.execute(
        select(EventoModel)
        .where(
            EventoModel.aggregate_type == AGGREGATE_TYPE_ACTIVIDAD,
            EventoModel.aggregate_id.in_(actividad_ids),
        )
        .order_by(EventoModel.aggregate_id, EventoModel.sequence_number)
    )
    return _streams_vigentes(list(resultado.scalars().all()))


def _streams_vigentes(modelos: list[EventoModel]) -> list[list[EventoAlmacenado]]:
    """Agrupa por actividad y omite las eliminadas (`US-MF-02`), antes de reconstruirlas."""
    streams = [list(grupo) for _, grupo in groupby(modelos, key=lambda modelo: modelo.aggregate_id)]
    return [
        [a_evento_almacenado(evento) for evento in stream]
        for stream in streams
        if all(evento.event_type != EVENT_TYPE_ACTIVIDAD_ELIMINADA for evento in stream)
    ]


def a_evento_almacenado(evento: EventoModel) -> EventoAlmacenado:
    """Adapta una fila `EventoModel` (ORM) al DTO puro que espera `.reconstruir()`."""
    return EventoAlmacenado(
        sequence_number=evento.sequence_number,
        event_type=evento.event_type,
        payload=evento.payload,
        occurred_at=evento.occurred_at,
        schema_version=evento.schema_version,
    )


def _actividad_abierta_y_visible(
    actividad: ActividadEvaluativaPeriodoAbierto, comision_id: UUID, ahora: datetime
) -> bool:
    """Filtro de `listar_actividades_abiertas`: la regla de la actividad (`US-RT-02`)."""
    return actividad.esta_abierta(ahora) and es_de_comision(actividad.comisiones_ids, comision_id)


async def actividades_visibles(
    session: AsyncSession, materia_id: UUID, comision_id: UUID, ahora: datetime
) -> list[ActividadDeComision]:
    """Actividades de la comisión que ya terminaron a `ahora` (`US-RT-03`), por título.

    La usa `ActividadesDeComisionConsultaPortInProcess` (`US-MF-04b`); vive acá porque comparte la
    lectura de streams y las excepciones de `ADR-026` de este módulo.
    """
    streams = await _streams_actividad_de_materia(session, materia_id)
    actividades = [
        ActividadEvaluativaPeriodoAbierto.reconstruir(historia(eventos)) for eventos in streams
    ]
    visibles = [
        ActividadDeComision(id=actividad.id, titulo=actividad.titulo)
        for actividad in actividades
        if es_de_comision(actividad.comisiones_ids, comision_id)
        and esta_terminada(actividad, ahora)
    ]
    return sorted(visibles, key=lambda actividad: actividad.titulo.casefold())
