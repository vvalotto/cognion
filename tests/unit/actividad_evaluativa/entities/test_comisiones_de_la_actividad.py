"""`US-RT-02`: la actividad sabe de qué comisiones es y cuándo está abierta."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
    es_de_comision,
)
from src.actividad_evaluativa.entities.eventos import ActividadEvaluativaCreada, ComisionesAsignadas
from src.actividad_evaluativa.entities.eventos_registro import desde_almacen, para_almacenar
from src.actividad_evaluativa.entities.ports.event_store_port import EventoAlmacenado

pytestmark = pytest.mark.historia("US-RT-02")

AHORA = datetime(2026, 12, 10, 12, tzinfo=UTC)


def _actividad(comisiones: frozenset | None) -> ActividadEvaluativaPeriodoAbierto:
    return ActividadEvaluativaPeriodoAbierto(
        id=uuid4(),
        materia_id=uuid4(),
        fecha_apertura=AHORA - timedelta(days=1),
        fecha_cierre=AHORA + timedelta(days=1),
        cantidad_preguntas=5,
        cantidad_intentos_permitidos=1,
        comisiones_ids=comisiones or frozenset(),
    )


def test_es_de_comision_solo_con_las_suyas():
    propia = uuid4()
    actividad = _actividad(frozenset({propia}))

    assert es_de_comision(actividad.comisiones_ids, propia)
    assert not es_de_comision(actividad.comisiones_ids, uuid4())
    assert not es_de_comision(actividad.comisiones_ids, None)


def test_sin_comisiones_no_es_de_ninguna():
    assert not es_de_comision(_actividad(None).comisiones_ids, uuid4())


@pytest.mark.parametrize(
    ("desplazamiento", "cerrada", "esperada"),
    [(0, False, True), (-2, False, False), (2, False, False), (0, True, False)],
)
def test_esta_abierta(desplazamiento, cerrada, esperada):
    actividad = _actividad(frozenset({uuid4()}))
    actividad.cerrada_manualmente = cerrada

    assert actividad.esta_abierta(AHORA + timedelta(days=desplazamiento)) is esperada


def test_reconstruir_aplica_las_comisiones_asignadas():
    actividad_id, comisiones = uuid4(), frozenset({uuid4(), uuid4()})
    creada = ActividadEvaluativaCreada(
        actividad_id=actividad_id,
        materia_id=uuid4(),
        fecha_apertura=AHORA,
        fecha_cierre=AHORA + timedelta(days=1),
        cantidad_preguntas=5,
        cantidad_intentos_permitidos=1,
        ocurrido_en=AHORA,
    )
    asignadas = ComisionesAsignadas(
        actividad_id=actividad_id, comisiones_ids=comisiones, ocurrido_en=AHORA
    )

    actividad = ActividadEvaluativaPeriodoAbierto.reconstruir([creada, asignadas])

    assert actividad.comisiones_ids == comisiones
    assert es_de_comision(actividad.comisiones_ids, next(iter(comisiones)))


def test_el_evento_va_y_vuelve_del_almacen():
    evento = ComisionesAsignadas(
        actividad_id=uuid4(), comisiones_ids=frozenset({uuid4(), uuid4()}), ocurrido_en=AHORA
    )
    para_guardar = para_almacenar(evento)

    leido = desde_almacen(
        EventoAlmacenado(
            sequence_number=1,
            event_type=para_guardar.event_type,
            payload=para_guardar.payload,
            occurred_at=AHORA,
            schema_version=para_guardar.schema_version,
        )
    )

    assert leido == evento
