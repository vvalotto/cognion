"""`Comision.exigir_admite_estudiantes`: una sola regla de alta (`US-RT-05`)."""

from uuid import uuid4

import pytest

from src.identidad.entities.comision import Comision
from src.identidad.entities.errors import ComisionCerrada, ComisionDeshabilitada


def _comision() -> Comision:
    return Comision.crear(uuid4(), "lu 10-12", uuid4())


def test_una_comision_activa_y_abierta_admite_estudiantes():
    _comision().exigir_admite_estudiantes()


def test_una_comision_cerrada_no_admite_estudiantes():
    comision = _comision()
    comision.cerrada = True

    with pytest.raises(ComisionCerrada):
        comision.exigir_admite_estudiantes()


def test_una_comision_de_baja_no_admite_estudiantes():
    comision = _comision()
    comision.deshabilitar()

    with pytest.raises(ComisionDeshabilitada):
        comision.exigir_admite_estudiantes()


def test_de_baja_y_cerrada_se_dice_que_esta_de_baja():
    comision = _comision()
    comision.cerrada = True
    comision.deshabilitar()

    with pytest.raises(ComisionDeshabilitada):
        comision.exigir_admite_estudiantes()


def test_reactivada_vuelve_a_admitir():
    comision = _comision()
    comision.deshabilitar()
    comision.activar()

    comision.exigir_admite_estudiantes()


def test_el_rechazo_de_baja_lleva_su_codigo():
    assert ComisionDeshabilitada.codigo == "comision_deshabilitada"
