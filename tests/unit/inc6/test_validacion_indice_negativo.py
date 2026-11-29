"""Rechazo de `opcion_indice` negativo (revisión manual 2026-09-26).

Desde `US-12.3.3` la forma de la respuesta no la revisa el borde HTTP sino la regla del tipo, en Banco.
"""

import pytest

from src.banco_preguntas.entities.errors import FormaDeRespuestaInvalida
from src.banco_preguntas.entities.opcion import Opcion
from src.banco_preguntas.entities.regla_de_respuesta import ReglaOpcionMultiple

REGLA = ReglaOpcionMultiple((Opcion("A", True), Opcion("B", False)))


def test_rechaza_opcion_indice_negativo() -> None:
    """Un índice de opción negativo nunca es una opción válida (422)."""
    with pytest.raises(FormaDeRespuestaInvalida):
        REGLA.validar({"opcion_indice": -1})


def test_acepta_opcion_indice_cero() -> None:
    """El índice 0 (primera opción) es válido."""
    REGLA.validar({"opcion_indice": 0})
