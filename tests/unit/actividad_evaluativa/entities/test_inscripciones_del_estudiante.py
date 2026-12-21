"""`InscripcionesDelEstudiante`: qué puede ver y rendir quien tiene varias comisiones."""

from uuid import uuid4

import pytest

from src.actividad_evaluativa.entities.inscripciones_del_estudiante import (
    InscripcionEnComision,
    InscripcionesDelEstudiante,
)

pytestmark = pytest.mark.historia("US-13.1.2")

A, B, G = uuid4(), uuid4(), uuid4()


def _con(*filas: tuple) -> InscripcionesDelEstudiante:
    return InscripcionesDelEstudiante(tuple(InscripcionEnComision(*f) for f in filas))


@pytest.mark.parametrize(
    "inscripciones, ve, rinde",
    [
        (_con(), False, False),
        (_con((G, True, True)), False, False),
        (_con((A, False, True)), False, False),
        (_con((A, True, False)), True, False),
        (_con((A, True, True)), True, True),
        (_con((A, True, False), (B, True, True)), True, True),
        (_con((A, True, False), (G, True, True)), True, False),
    ],
    ids=["ninguna", "otra", "de-baja", "cerrada", "abierta", "recursa-en-b", "abierta-es-otra"],
)
def test_ver_y_rendir_una_actividad_de_a_y_b(inscripciones, ve, rinde):
    assert inscripciones.puede_ver({A, B}) is ve
    assert inscripciones.puede_rendir({A, B}) is rinde


def test_comisiones_activas_excluye_las_de_baja():
    assert _con((A, False, True), (G, True, True)).comisiones_activas() == [G]


def test_comisiones_en_las_que_estuvo_incluye_las_de_baja():
    assert _con((A, False, True), (G, True, True)).comisiones_en_las_que_estuvo() == {A, G}


@pytest.mark.parametrize(
    "inscripciones, esperada",
    [
        (_con(), None),
        (_con((G, True, True)), None),
        (_con((A, False, True)), A),
        (_con((A, False, True), (B, True, False)), B),
        (_con((A, True, False), (B, True, True)), B),
    ],
    ids=["ninguna", "ajena", "solo-de-baja", "activa-antes-que-baja", "abierta-primero"],
)
def test_comision_que_lo_representa(inscripciones, esperada):
    assert inscripciones.comision_de({A, B}) == esperada


@pytest.mark.parametrize(
    "inscripciones, empezada, abre",
    [
        (_con((A, True, True)), False, True),
        (_con((A, False, True)), False, False),
        (_con((A, False, True)), True, True),
        (_con((G, True, True)), True, False),
    ],
    ids=["activa", "de-baja-sin-empezar", "de-baja-empezada", "ajena-empezada"],
)
def test_abrir_una_actividad_de_a(inscripciones, empezada, abre):
    assert inscripciones.puede_abrir({A}, empezada=empezada) is abre
