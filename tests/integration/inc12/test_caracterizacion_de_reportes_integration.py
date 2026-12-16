"""Caracterización de los siete reportes de Analytics (`US-12.4.4`, `AC-03`).

Escrita con el código anterior al cambio: una historia mezclada (dos materias, dos comisiones,
evaluaciones sin finalizar, respuestas repetidas, empates y una sesión en vivo) con identificadores
y fechas fijos, y la salida completa de cada reporte guardada en `golden/reportes_de_analytics.json`.

Requiere una base descartable (`DATABASE_URL` inline).
"""

from __future__ import annotations

import json
from collections.abc import AsyncIterator
from dataclasses import asdict, is_dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any
from uuid import NAMESPACE_OID, UUID, uuid5

import pytest
from sqlalchemy import insert, text

from src.actividad_evaluativa.entities import eventos, eventos_en_vivo
from src.actividad_evaluativa.entities.eventos_registro import para_almacenar
from src.actividad_evaluativa.entities.pregunta_asignada import PreguntaAsignada
from src.actividad_evaluativa.frameworks.db.models import EventoModel, RankingPorSesionModel
from src.analytics.entities.ports.comision_consulta_port import (
    ComisionConsultaPort,
    ComisionResumen,
    EstudianteResumen,
)
from src.analytics.entities.ports.pregunta_metadato_consulta_port import (
    MetadatoPreguntaResumen,
    PreguntaMetadatoConsultaPort,
)
from src.analytics.frameworks.adapters.evaluacion_desempeno_consulta_port_in_process import (
    EvaluacionDesempenoConsultaPortInProcess,
)
from src.analytics.frameworks.adapters.sesion_en_vivo_desempeno_consulta_port_in_process import (
    SesionEnVivoDesempenoConsultaPortInProcess,
)
from src.analytics.use_cases.obtener_completitud_por_actividad import (
    ObtenerCompletitudPorActividadUseCase,
)
from src.analytics.use_cases.obtener_desempeno_estudiante import ObtenerDesempenoEstudianteUseCase
from src.analytics.use_cases.obtener_desempeno_por_comision import (
    ObtenerDesempenoPorComisionUseCase,
)
from src.analytics.use_cases.obtener_evolucion_temporal_comision import (
    ObtenerEvolucionTemporalComisionUseCase,
)
from src.analytics.use_cases.obtener_evolucion_temporal_estudiante import (
    ObtenerEvolucionTemporalEstudianteUseCase,
)
from src.analytics.use_cases.obtener_ranking_preguntas_falladas import (
    ObtenerRankingPreguntasFalladasUseCase,
)
from src.analytics.use_cases.obtener_tasa_error_por_tema import ObtenerTasaErrorPorTemaUseCase
from src.shared.frameworks.db import SessionLocal

GOLDEN = Path(__file__).parent / "golden" / "reportes_de_analytics.json"
CERRADO = datetime(2020, 3, 1, 10, tzinfo=UTC)


def _id(nombre: str) -> UUID:
    return uuid5(NAMESPACE_OID, nombre)


DOCENTE = _id("docente")
MATERIA, OTRA_MATERIA = _id("materia"), _id("otra-materia")
COMISION, OTRA_COMISION = _id("comision"), _id("otra-comision")
NOMINAS = {
    COMISION: [_id(f"alumno-{n}") for n in range(4)],
    OTRA_COMISION: [_id(f"alumno-{n}") for n in range(4, 6)],
}
PREGUNTAS = [_id(f"pregunta-{n}") for n in range(4)]
ACTIVIDADES = [_id(f"actividad-{n}") for n in range(4)]


class _Comisiones(ComisionConsultaPort):
    async def obtener_cierre(self, comision_id):  # type: ignore[no-untyped-def]

        return None

    async def listar_comisiones_por_materia(self, materia_id: UUID) -> list[ComisionResumen]:
        return [ComisionResumen(id=c, horario=f"Horario {i}") for i, c in enumerate(NOMINAS)]

    async def listar_estudiantes(self, comision_id: UUID) -> list[EstudianteResumen]:
        return [EstudianteResumen(id=a, nombre=str(a)[:8]) for a in NOMINAS[comision_id]]

    async def comisiones_del_docente(self, docente_id: UUID, materia_id: UUID) -> frozenset[UUID]:
        return frozenset(NOMINAS)

    async def estudiante_estuvo_en(self, estudiante_id: UUID, comision_id: UUID) -> bool:
        return True

    async def esta_asignado_a_materia(self, docente_id: UUID, materia_id: UUID) -> bool:
        return True

    async def esta_asignado_a_comision(self, docente_id: UUID, comision_id: UUID) -> bool:
        return True


class _Metadatos(PreguntaMetadatoConsultaPort):
    async def obtener_metadatos(
        self, pregunta_ids: list[UUID]
    ) -> dict[UUID, MetadatoPreguntaResumen]:
        return {
            p: MetadatoPreguntaResumen(
                unidad_tematica=f"Unidad {n % 2}", tema=f"Tema {n % 3}", enunciado=f"P{n}"
            )
            for n, p in enumerate(PREGUNTAS)
            if p in pregunta_ids
        }


def _filas(tipo: str, agregado: UUID, hechos: list[Any]) -> list[dict[str, Any]]:
    filas = []
    for numero, hecho in enumerate(hechos, start=1):
        guardado = para_almacenar(hecho)
        filas.append(
            {
                "id": uuid5(agregado, str(numero)),
                "aggregate_type": tipo,
                "aggregate_id": agregado,
                "sequence_number": numero,
                "event_type": guardado.event_type,
                "payload": guardado.payload,
                "occurred_at": guardado.ocurrido_en,
                "schema_version": guardado.schema_version,
            }
        )
    return filas


def _actividad(numero: int, materia: UUID, abierta: bool) -> list[dict[str, Any]]:
    actividad = ACTIVIDADES[numero]
    creada = eventos.ActividadEvaluativaCreada(
        actividad_id=actividad,
        materia_id=materia,
        fecha_apertura=CERRADO - timedelta(days=30),
        fecha_cierre=datetime(2999, 1, 1, tzinfo=UTC) if abierta else CERRADO,
        cantidad_preguntas=4,
        cantidad_intentos_permitidos=2,
        titulo=f"Actividad {numero}",
        comisiones_ids=frozenset({COMISION, OTRA_COMISION}),
        ocurrido_en=CERRADO - timedelta(days=30),
    )
    return _filas("ActividadEvaluativaPeriodoAbierto", actividad, [creada])


def _evaluacion(
    alumno: UUID, numero: int, respuestas: list[tuple[int, bool]], finalizada: bool
) -> list[dict[str, Any]]:
    evaluacion = uuid5(alumno, f"evaluacion-{numero}")
    cuando = CERRADO - timedelta(days=20 - numero)
    hechos: list[Any] = [
        eventos.EvaluacionIniciada(
            evaluacion_id=evaluacion,
            actividad_id=ACTIVIDADES[numero],
            estudiante_id=alumno,
            preguntas_asignadas=[PreguntaAsignada(p, i) for i, p in enumerate(PREGUNTAS)],
            ocurrido_en=cuando,
        )
    ]
    hechos += [
        eventos.RespuestaRegistrada(
            respuesta_id=uuid5(evaluacion, f"respuesta-{i}"),
            evaluacion_id=evaluacion,
            pregunta_id=PREGUNTAS[pregunta],
            numero_intento=1,
            contenido={"valor": True},
            es_correcta=correcta,
            ocurrido_en=cuando + timedelta(minutes=i),
        )
        for i, (pregunta, correcta) in enumerate(respuestas)
    ]
    if finalizada:
        hechos.append(
            eventos.EvaluacionFinalizada(
                evaluacion_id=evaluacion,
                actor="estudiante",
                ocurrido_en=cuando + timedelta(hours=1),
            )
        )
    return _filas("Evaluacion", evaluacion, hechos)


def _periodo_abierto() -> list[dict[str, Any]]:
    a, b, c, d, e, _sin_actividad = NOMINAS[COMISION] + NOMINAS[OTRA_COMISION]
    filas = _actividad(0, MATERIA, abierta=False) + _actividad(1, MATERIA, abierta=False)
    filas += _actividad(2, MATERIA, abierta=True) + _actividad(3, OTRA_MATERIA, abierta=False)
    # `a` repite una pregunta (vale la última); `b` empata con `a`; `c` no finaliza; `d` no rinde.
    filas += _evaluacion(a, 0, [(0, False), (1, True), (0, True), (2, False)], finalizada=True)
    filas += _evaluacion(a, 1, [(0, False), (1, False), (2, True), (3, True)], finalizada=True)
    filas += _evaluacion(b, 0, [(0, True), (1, True), (2, False)], finalizada=True)
    filas += _evaluacion(b, 2, [(0, False)], finalizada=False)
    filas += _evaluacion(c, 0, [(3, False)], finalizada=False)
    filas += _evaluacion(e, 0, [(0, False), (3, True)], finalizada=True)
    filas += _evaluacion(a, 3, [(0, False)], finalizada=True)
    return filas


def _en_vivo() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    sesion = _id("sesion")
    cuando = CERRADO - timedelta(days=2)
    hechos = [
        eventos_en_vivo.SesionEnVivoCreada(
            sesion_id=sesion,
            comision_id=COMISION,
            materia_id=MATERIA,
            preguntas=[PreguntaAsignada(p, i) for i, p in enumerate(PREGUNTAS[:2])],
            tiempo_limite_por_pregunta_segundos=30,
            ocurrido_en=cuando,
        ),
        eventos_en_vivo.SesionEnVivoFinalizada(
            sesion_id=sesion, ocurrido_en=cuando + timedelta(hours=1)
        ),
    ]
    filas = _filas("ActividadEvaluativaEnVivo", sesion, hechos)
    ranking = []
    for posicion, alumno in enumerate(NOMINAS[COMISION][:2]):
        participacion = uuid5(alumno, "participacion")
        filas += _filas(
            "ParticipacionEnVivo",
            participacion,
            [
                eventos_en_vivo.EstudianteUnido(
                    sesion_id=sesion, estudiante_id=alumno, unido_en=cuando
                ),
                eventos_en_vivo.RespuestaEnVivoRegistrada(
                    sesion_id=sesion,
                    estudiante_id=alumno,
                    pregunta_id=PREGUNTAS[0],
                    contenido={"valor": True},
                    es_correcta=posicion == 0,
                    tiempo_respuesta_segundos=2.0,
                    puntaje=900 if posicion == 0 else 0,
                    ocurrido_en=cuando + timedelta(minutes=1),
                ),
            ],
        )
        ranking.append(
            {
                "sesion_id": sesion,
                "estudiante_id": alumno,
                "puntaje_acumulado": 900 if posicion == 0 else 0,
                "ultima_actualizacion": cuando,
            }
        )
    return filas, ranking


async def _vaciar() -> None:
    async with SessionLocal() as sesion:
        await sesion.execute(text("DELETE FROM events"))
        await sesion.execute(text("DELETE FROM ranking_por_sesion"))
        await sesion.commit()


@pytest.fixture
async def historia_mezclada() -> AsyncIterator[None]:
    """Siembra la historia y la borra al terminar."""
    await _vaciar()
    filas, ranking = _en_vivo()
    async with SessionLocal() as sesion:
        await sesion.execute(insert(EventoModel), _periodo_abierto() + filas)
        await sesion.execute(insert(RankingPorSesionModel), ranking)
        await sesion.commit()
    yield
    await _vaciar()


def _plano(valor: Any) -> Any:
    if is_dataclass(valor) and not isinstance(valor, type):
        return _plano(asdict(valor))
    if isinstance(valor, dict):
        return {str(k): _plano(v) for k, v in valor.items()}
    if isinstance(valor, list | tuple):
        return [_plano(v) for v in valor]
    if isinstance(valor, UUID | datetime):
        return str(valor)
    return getattr(valor, "value", valor)


async def _salidas() -> dict[str, Any]:
    comisiones, metadatos = _Comisiones(), _Metadatos()
    alumnos = NOMINAS[COMISION] + NOMINAS[OTRA_COMISION][:1]
    async with SessionLocal() as sesion:
        evaluaciones = EvaluacionDesempenoConsultaPortInProcess(sesion)
        en_vivo = SesionEnVivoDesempenoConsultaPortInProcess(sesion)
        desempeno = ObtenerDesempenoEstudianteUseCase(evaluaciones, en_vivo, comisiones)
        evolucion = ObtenerEvolucionTemporalEstudianteUseCase(evaluaciones, comisiones)
        ranking = ObtenerRankingPreguntasFalladasUseCase(evaluaciones, comisiones, metadatos)
        tasa = ObtenerTasaErrorPorTemaUseCase(evaluaciones, comisiones, metadatos)
        completitud = ObtenerCompletitudPorActividadUseCase(evaluaciones, comisiones)
        salidas: dict[str, Any] = {}
        for nombre, comision in (("comision", COMISION), ("otra_comision", OTRA_COMISION)):
            salidas[f"desempeno_por_{nombre}"] = await ObtenerDesempenoPorComisionUseCase(
                comisiones, evaluaciones
            ).execute(MATERIA, comision, DOCENTE)
            salidas[f"evolucion_de_{nombre}"] = await ObtenerEvolucionTemporalComisionUseCase(
                comisiones, evaluaciones
            ).execute(MATERIA, comision, DOCENTE)
        for indice, alumno in enumerate(alumnos):
            salidas[f"desempeno_{indice}"] = await desempeno.execute(alumno, MATERIA)
            salidas[f"evolucion_{indice}"] = await evolucion.execute(alumno, MATERIA, DOCENTE)
        for nombre, filtro in (("materia", None), ("comision", COMISION)):
            salidas[f"ranking_{nombre}"] = await ranking.execute(MATERIA, filtro, DOCENTE)
            salidas[f"tasa_{nombre}"] = await tasa.execute(MATERIA, filtro, DOCENTE)
        for numero in range(3):
            salidas[f"completitud_{numero}"] = await completitud.execute(
                ACTIVIDADES[numero], DOCENTE
            )
    return {nombre: _plano(salida) for nombre, salida in salidas.items()}


async def test_los_reportes_devuelven_lo_mismo(historia_mezclada: None) -> None:
    """Cada reporte da exactamente lo que daba antes de acotar las lecturas."""
    actuales = await _salidas()

    if not GOLDEN.exists():
        GOLDEN.write_text(
            json.dumps(actuales, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    assert actuales == json.loads(GOLDEN.read_text(encoding="utf-8"))
