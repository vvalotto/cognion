"""Cota del índice de opción en una respuesta de opción múltiple (`RI-07`)."""

from __future__ import annotations

import pytest

from src.banco_preguntas.entities.errors import FormaDeRespuestaInvalida
from src.banco_preguntas.entities.opcion import Opcion
from src.banco_preguntas.entities.regla_de_respuesta import (
    INDICE_DE_OPCION_MAXIMO,
    ReglaOpcionMultiple,
)

pytestmark = pytest.mark.historia("US-ADJ-70")

REGLA = ReglaOpcionMultiple((Opcion("A", False), Opcion("B", True)))


@pytest.mark.parametrize("indice", [0, 1, 2, INDICE_DE_OPCION_MAXIMO])
def test_se_acepta_hasta_el_maximo_aunque_la_opcion_ya_no_exista(indice: int) -> None:
    REGLA.validar({"opcion_indice": indice})


@pytest.mark.parametrize("indice", [-1, INDICE_DE_OPCION_MAXIMO + 1, 10**50])
def test_fuera_del_rango_se_rechaza(indice: int) -> None:
    with pytest.raises(FormaDeRespuestaInvalida, match="entero de 0 a 999"):
        REGLA.validar({"opcion_indice": indice})
