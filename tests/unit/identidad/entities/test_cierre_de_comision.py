"""`Comision.cerrar`, `reabrir` y `exigir_abierta` (`US-MF-04a`)."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest

from src.identidad.entities.comision import Comision
from src.identidad.entities.errors import (
    ComisionCerrada,
    ComisionDeshabilitada,
    ComisionNoCerrada,
    ComisionYaCerrada,
)

AHORA = datetime(2026, 12, 6, 10, 0, tzinfo=UTC)


def _comision() -> Comision:
    return Comision.crear(uuid4(), "lu 10-12", uuid4())


def test_una_comision_nueva_esta_abierta_y_sin_registro():
    comision = _comision()

    assert comision.cerrada is False
    assert comision.cerrada_por is None
    assert comision.reabierta_por is None
    comision.exigir_abierta()


def test_cerrar_registra_quien_y_cuando():
    comision, docente = _comision(), uuid4()

    comision.cerrar(docente, AHORA)

    assert comision.cerrada is True
    assert (comision.cerrada_por, comision.cerrada_en) == (docente, AHORA)


def test_cerrar_dos_veces_es_conflicto():
    comision = _comision()
    comision.cerrar(uuid4(), AHORA)

    with pytest.raises(ComisionYaCerrada):
        comision.cerrar(uuid4(), AHORA)


def test_no_se_cierra_una_comision_deshabilitada():
    comision = _comision()
    comision.deshabilitar()

    with pytest.raises(ComisionDeshabilitada):
        comision.cerrar(uuid4(), AHORA)


def test_reabrir_registra_quien_y_cuando_y_conserva_el_cierre():
    comision, cerro, reabrio = _comision(), uuid4(), uuid4()
    comision.cerrar(cerro, AHORA)

    comision.reabrir(reabrio, AHORA)

    assert comision.cerrada is False
    assert (comision.reabierta_por, comision.reabierta_en) == (reabrio, AHORA)
    assert comision.cerrada_por == cerro
    comision.exigir_abierta()


def test_reabrir_una_abierta_es_conflicto():
    with pytest.raises(ComisionNoCerrada):
        _comision().reabrir(uuid4(), AHORA)


def test_no_se_reabre_una_comision_deshabilitada():
    comision = _comision()
    comision.cerrar(uuid4(), AHORA)
    comision.deshabilitar()

    with pytest.raises(ComisionDeshabilitada):
        comision.reabrir(uuid4(), AHORA)


def test_exigir_abierta_rechaza_una_cerrada():
    comision = _comision()
    comision.cerrar(uuid4(), AHORA)

    with pytest.raises(ComisionCerrada):
        comision.exigir_abierta()
