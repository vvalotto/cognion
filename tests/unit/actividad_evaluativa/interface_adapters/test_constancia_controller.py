"""`ConstanciaController` y su presenter: pasan el PDF y el nombre sin tocarlos."""

from uuid import uuid4

import pytest

from src.actividad_evaluativa.entities.constancia import ConstanciaGenerada
from src.actividad_evaluativa.interface_adapters.controllers.constancia_controller import (
    ConstanciaController,
)
from src.actividad_evaluativa.interface_adapters.presenters.constancia_presenter import (
    ConstanciaSalida,
    presentar_constancia,
)

pytestmark = pytest.mark.historia("US-MF-03")


class _CasoDeUso:
    def __init__(self):
        self.llamadas = []

    async def execute(self, evaluacion_id, estudiante_id):
        self.llamadas.append((evaluacion_id, estudiante_id))
        return ConstanciaGenerada(b"%PDF-x", "evaluacion-x.pdf")


def test_el_presenter_arma_la_salida():
    salida = presentar_constancia(ConstanciaGenerada(b"%PDF-x", "evaluacion-x.pdf"))

    assert salida == ConstanciaSalida(b"%PDF-x", "evaluacion-x.pdf")


async def test_el_controller_delega_en_el_caso_de_uso():
    caso = _CasoDeUso()
    evaluacion_id, estudiante_id = uuid4(), uuid4()

    salida = await ConstanciaController(caso).obtener_constancia(evaluacion_id, estudiante_id)

    assert caso.llamadas == [(evaluacion_id, estudiante_id)]
    assert salida.nombre_archivo == "evaluacion-x.pdf"
