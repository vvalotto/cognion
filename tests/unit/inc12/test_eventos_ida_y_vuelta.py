"""`US-12.3.2`: cada evento vuelve igual desde su forma persistida, y el registro rechaza lo que no conoce."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Any

import pytest

from src.actividad_evaluativa.entities import eventos as periodo
from src.actividad_evaluativa.entities import eventos_en_vivo as vivo
from src.actividad_evaluativa.entities.eventos_registro import (
    VersionDeEventoDesconocida,
    desde_almacen,
    historia,
    para_almacenar,
)
from src.actividad_evaluativa.entities.ports.event_store_port import EventoAlmacenado
from src.actividad_evaluativa.entities.pregunta_asignada import PreguntaAsignada

AHORA = datetime(2026, 11, 29, 12, 0, tzinfo=UTC)
A, B, C = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
PREGUNTAS = [PreguntaAsignada(A, 0), PreguntaAsignada(B, 1)]
CONTENIDO: dict[str, Any] = {"valor": True}

EVENTOS = [
    periodo.ActividadEvaluativaCreada(
        actividad_id=A,
        materia_id=B,
        fecha_apertura=AHORA,
        fecha_cierre=AHORA,
        cantidad_preguntas=2,
        cantidad_intentos_permitidos=1,
        titulo="Parcial",
        comisiones_ids=frozenset({C}),
        unidad_tematica="U1",
        tema="T",
        ocurrido_en=AHORA,
    ),
    periodo.PeriodoDisponibilidadModificado(
        actividad_id=A, nueva_fecha_cierre=AHORA, ocurrido_en=AHORA
    ),
    periodo.TituloActividadModificado(actividad_id=A, nuevo_titulo="Otro", ocurrido_en=AHORA),
    periodo.ActividadEvaluativaCerrada(actividad_id=A, ocurrido_en=AHORA),
    periodo.EvaluacionIniciada(
        evaluacion_id=A,
        actividad_id=B,
        estudiante_id=C,
        preguntas_asignadas=PREGUNTAS,
        ocurrido_en=AHORA,
    ),
    periodo.RespuestaRegistrada(
        respuesta_id=A,
        evaluacion_id=B,
        pregunta_id=C,
        numero_intento=1,
        contenido=CONTENIDO,
        es_correcta=True,
        ocurrido_en=AHORA,
    ),
    periodo.EvaluacionSuspendida(evaluacion_id=A, actor="sistema", ocurrido_en=AHORA),
    periodo.EvaluacionReanudada(evaluacion_id=A, ocurrido_en=AHORA),
    periodo.EvaluacionFinalizada(evaluacion_id=A, actor="estudiante", ocurrido_en=AHORA),
    vivo.SesionEnVivoCreada(
        sesion_id=A,
        comision_id=B,
        materia_id=C,
        preguntas=PREGUNTAS,
        tiempo_limite_por_pregunta_segundos=30,
        ocurrido_en=AHORA,
    ),
    vivo.EstudianteUnido(sesion_id=A, estudiante_id=B, unido_en=AHORA),
    vivo.SesionEnVivoIniciada(
        sesion_id=A,
        pregunta_actual_indice=0,
        pregunta_id=B,
        enunciado="¿?",
        tipo="verdadero_falso",
        ocurrido_en=AHORA,
    ),
    vivo.SiguientePreguntaPresentada(
        sesion_id=A,
        pregunta_actual_indice=1,
        pregunta_id=B,
        enunciado="¿?",
        tipo="opcion_multiple",
        ocurrido_en=AHORA,
    ),
    vivo.OpcionesEnVivoMostradas(
        sesion_id=A, pregunta_actual_indice=0, pregunta_id=B, opciones=["a", "b"], ocurrido_en=AHORA
    ),
    vivo.PreguntaEnVivoCerrada(
        sesion_id=A, pregunta_actual_indice=0, pregunta_id=B, ocurrido_en=AHORA
    ),
    vivo.SesionEnVivoFinalizada(sesion_id=A, ocurrido_en=AHORA),
    vivo.SesionEnVivoCancelada(sesion_id=A, ocurrido_en=AHORA),
    vivo.RespuestaEnVivoRegistrada(
        sesion_id=A,
        estudiante_id=B,
        pregunta_id=C,
        contenido=CONTENIDO,
        es_correcta=True,
        tiempo_respuesta_segundos=1.5,
        puntaje=900,
        ocurrido_en=AHORA,
    ),
]


def _almacenado(event_type: str, payload: dict[str, Any], version: int = 1) -> EventoAlmacenado:
    return EventoAlmacenado(1, event_type, payload, AHORA, schema_version=version)


def test_estan_los_18() -> None:
    assert len({type(e) for e in EVENTOS}) == 18


@pytest.mark.parametrize("evento", EVENTOS, ids=lambda e: type(e).__name__)
def test_vuelve_igual_desde_su_forma_persistida(evento: Any) -> None:
    guardado = para_almacenar(evento)

    assert guardado.event_type == type(evento).__name__
    assert guardado.ocurrido_en == AHORA
    assert desde_almacen(_almacenado(guardado.event_type, guardado.payload)) == evento


def test_un_tipo_sin_efecto_se_ignora() -> None:
    assert historia([_almacenado("AlgoQueNoExiste", {})]) == []


def test_una_version_desconocida_es_un_error() -> None:
    with pytest.raises(VersionDeEventoDesconocida):
        desde_almacen(_almacenado("EvaluacionReanudada", {}, version=2))


def test_los_campos_agregados_con_el_tiempo_tienen_valor_por_defecto() -> None:
    antiguo = para_almacenar(EVENTOS[0]).payload
    for campo in ("titulo", "comisiones_ids", "unidad_tematica", "tema"):
        del antiguo[campo]

    evento = desde_almacen(_almacenado("ActividadEvaluativaCreada", antiguo))

    assert isinstance(evento, periodo.ActividadEvaluativaCreada)
    assert (evento.titulo, evento.comisiones_ids, evento.unidad_tematica, evento.tema) == (
        "",
        frozenset(),
        None,
        None,
    )
