"""`US-RT-02`: la actividad sabe de qué comisiones es y cuándo está abierta."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
)
from src.actividad_evaluativa.entities.errors import (
    ComisionesRequeridas,
    ComisionesYaAsignadas,
)
from src.actividad_evaluativa.entities.eventos import ComisionesAsignadas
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


def test_crear_sin_comisiones_se_rechaza():
    with pytest.raises(ComisionesRequeridas):
        ActividadEvaluativaPeriodoAbierto.crear(
            uuid4(), AHORA, AHORA + timedelta(days=1), 5, 1, ahora=AHORA
        )


def test_es_de_comision_solo_con_las_suyas():
    propia = uuid4()
    actividad = _actividad(frozenset({propia}))

    assert actividad.es_de_comision(propia)
    assert not actividad.es_de_comision(uuid4())
    assert not actividad.es_de_comision(None)


def test_sin_comisiones_no_es_de_ninguna():
    assert not _actividad(None).es_de_comision(uuid4())


@pytest.mark.parametrize(
    ("desplazamiento", "cerrada", "esperada"),
    [(0, False, True), (-2, False, False), (2, False, False), (0, True, False)],
)
def test_esta_abierta(desplazamiento, cerrada, esperada):
    actividad = _actividad(frozenset({uuid4()}))
    actividad.cerrada_manualmente = cerrada

    assert actividad.esta_abierta(AHORA + timedelta(days=desplazamiento)) is esperada


def test_asignar_comisiones_completa_una_actividad_sin_ellas():
    comisiones = frozenset({uuid4(), uuid4()})
    actividad = _actividad(None)

    evento = actividad.asignar_comisiones(comisiones, AHORA)

    assert actividad.comisiones_ids == comisiones
    assert evento.comisiones_ids == comisiones


def test_asignar_comisiones_no_reasigna():
    actividad = _actividad(frozenset({uuid4()}))

    with pytest.raises(ComisionesYaAsignadas):
        actividad.asignar_comisiones(frozenset({uuid4()}), AHORA)


def test_asignar_comisiones_vacias_se_rechaza():
    with pytest.raises(ComisionesRequeridas):
        _actividad(None).asignar_comisiones(frozenset(), AHORA)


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
