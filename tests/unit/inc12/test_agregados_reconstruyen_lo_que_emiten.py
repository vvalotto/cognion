"""`US-12.3.2`: reproducir los eventos que emitió un agregado da el mismo estado que el objeto que los emitió.

Es la guarda de `DM-01`: la operación y la reconstrucción pasan por la misma función de aplicación. Cada evento
va y vuelve por su forma persistida, como en el event store.
"""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta

from src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo import ActividadEvaluativaEnVivo
from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
)
from src.actividad_evaluativa.entities.conduccion_de_pregunta import ConduccionDePregunta
from src.actividad_evaluativa.entities.evaluacion import Evaluacion
from src.actividad_evaluativa.entities.eventos_base import EventoDeDominio
from src.actividad_evaluativa.entities.eventos_registro import historia, para_almacenar
from src.actividad_evaluativa.entities.participacion_en_vivo import ParticipacionEnVivo
from src.actividad_evaluativa.entities.ports.event_store_port import EventoAlmacenado

AHORA = datetime(2026, 11, 29, 12, 0, tzinfo=UTC)


def _en(segundos: int) -> datetime:
    return AHORA + timedelta(seconds=segundos)


def _releer(emitidos: list[EventoDeDominio]) -> list[EventoDeDominio]:
    guardados = [para_almacenar(e) for e in emitidos]
    return historia(
        EventoAlmacenado(n, g.event_type, g.payload, AHORA, g.schema_version)
        for n, g in enumerate(guardados, start=1)
    )


def test_actividad_de_periodo_abierto() -> None:
    actividad, creada = ActividadEvaluativaPeriodoAbierto.crear(
        uuid.uuid4(),
        AHORA,
        _en(1000),
        3,
        2,
        "Parcial",
        frozenset({uuid.uuid4()}),
        "U1",
        "T",
        ahora=AHORA,
    )
    emitidos: list[EventoDeDominio] = [
        creada,
        actividad.modificar_periodo(_en(2000), False, _en(1)),
        actividad.modificar_titulo("Otro", _en(2)),
        actividad.cerrar(_en(3)),
    ]

    assert ActividadEvaluativaPeriodoAbierto.reconstruir(_releer(emitidos)) == actividad
    assert [e.instante for e in emitidos] == [AHORA, _en(1), _en(2), _en(3)]


def test_evaluacion() -> None:
    preguntas = Evaluacion.armar_preguntas_asignadas([uuid.uuid4(), uuid.uuid4()])
    evaluacion, iniciada = Evaluacion.crear(uuid.uuid4(), uuid.uuid4(), preguntas, AHORA)
    pregunta = preguntas[0].pregunta_id
    emitidos: list[EventoDeDominio] = [
        iniciada,
        evaluacion.registrar_respuesta(pregunta, 2, {"valor": True}, True, _en(1)),
        evaluacion.suspender("estudiante", _en(2)),
        evaluacion.reanudar(_en(3)),
        evaluacion.registrar_respuesta(pregunta, 2, {"valor": False}, False, _en(4)),
        evaluacion.finalizar("sistema", _en(5)),
    ]

    assert Evaluacion.reconstruir(_releer(emitidos)) == evaluacion
    assert evaluacion.respuestas[0].confirmada_en == _en(1)
    assert evaluacion.iniciada_en == AHORA


def test_sesion_en_vivo_en_cada_paso() -> None:
    preguntas = Evaluacion.armar_preguntas_asignadas([uuid.uuid4(), uuid.uuid4()])
    sesion, creada = ActividadEvaluativaEnVivo.crear(
        uuid.uuid4(), uuid.uuid4(), preguntas, 30, ahora=AHORA
    )
    conduccion = ConduccionDePregunta(sesion)
    emitidos: list[EventoDeDominio] = [creada]
    pasos = [
        lambda: conduccion.iniciar("¿1?", "verdadero_falso", _en(1)),
        lambda: conduccion.mostrar_opciones(None, _en(2)),
        lambda: conduccion.cerrar_pregunta(_en(3)),
        lambda: conduccion.avanzar("¿2?", "opcion_multiple", _en(4)),
        lambda: conduccion.mostrar_opciones(["a", "b"], _en(5)),
        lambda: sesion.finalizar(_en(6)),
    ]

    for paso in pasos:
        emitidos.append(paso())
        assert ActividadEvaluativaEnVivo.reconstruir(_releer(emitidos)) == sesion


def test_sesion_en_vivo_cancelada() -> None:
    preguntas = Evaluacion.armar_preguntas_asignadas([uuid.uuid4()])
    sesion, creada = ActividadEvaluativaEnVivo.crear(
        uuid.uuid4(), uuid.uuid4(), preguntas, 30, ahora=AHORA
    )
    emitidos: list[EventoDeDominio] = [creada, sesion.cancelar(_en(1))]

    assert ActividadEvaluativaEnVivo.reconstruir(_releer(emitidos)) == sesion


def test_participacion_en_vivo() -> None:
    participacion, unido = ParticipacionEnVivo.unirse(uuid.uuid4(), uuid.uuid4(), AHORA)
    emitidos: list[EventoDeDominio] = [
        unido,
        participacion.responder(uuid.uuid4(), {"opcion_indice": 1}, True, 2.5, 900, _en(1)),
        participacion.responder(uuid.uuid4(), {"valor": False}, False, 3.0, 0, _en(2)),
    ]

    assert ParticipacionEnVivo.reconstruir(_releer(emitidos)) == participacion
