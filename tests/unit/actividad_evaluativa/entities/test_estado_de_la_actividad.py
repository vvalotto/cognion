"""`US-RT-03`: una actividad está abierta, terminada o programada, y no puede ser dos a la vez."""

from datetime import UTC, datetime, timedelta
from uuid import uuid4

import pytest

from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
    esta_terminada,
)

pytestmark = pytest.mark.historia("US-RT-03")

AHORA = datetime(2026, 12, 10, 12, tzinfo=UTC)


def _actividad(
    apertura: datetime, cierre: datetime, cerrada_a_mano: bool = False
) -> ActividadEvaluativaPeriodoAbierto:
    return ActividadEvaluativaPeriodoAbierto(
        id=uuid4(),
        materia_id=uuid4(),
        fecha_apertura=apertura,
        fecha_cierre=cierre,
        cantidad_preguntas=5,
        cantidad_intentos_permitidos=1,
        comisiones_ids=frozenset({uuid4()}),
        cerrada_manualmente=cerrada_a_mano,
    )


def test_una_actividad_en_su_periodo_esta_abierta_y_no_terminada() -> None:
    actividad = _actividad(AHORA - timedelta(days=1), AHORA + timedelta(days=1))

    assert actividad.esta_abierta(AHORA)
    assert not esta_terminada(actividad, AHORA)


def test_una_actividad_programada_no_esta_abierta_ni_terminada() -> None:
    actividad = _actividad(AHORA + timedelta(days=30), AHORA + timedelta(days=37))

    assert not actividad.esta_abierta(AHORA)
    assert not esta_terminada(actividad, AHORA)


def test_una_actividad_vencida_esta_terminada_y_no_abierta() -> None:
    actividad = _actividad(AHORA - timedelta(days=9), AHORA - timedelta(days=2))

    assert not actividad.esta_abierta(AHORA)
    assert esta_terminada(actividad, AHORA)


def test_una_actividad_cerrada_a_mano_esta_terminada_aunque_su_fecha_no_paso() -> None:
    actividad = _actividad(
        AHORA - timedelta(days=1), AHORA + timedelta(days=5), cerrada_a_mano=True
    )

    assert not actividad.esta_abierta(AHORA)
    assert esta_terminada(actividad, AHORA)


def test_el_instante_exacto_del_cierre_sigue_abierta() -> None:
    actividad = _actividad(AHORA - timedelta(days=1), AHORA)

    assert actividad.esta_abierta(AHORA)
    assert not esta_terminada(actividad, AHORA)
