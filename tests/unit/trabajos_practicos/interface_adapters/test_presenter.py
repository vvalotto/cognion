"""El presenter arma los tipos de salida sin perder orden ni anulaciones."""

from uuid import uuid4

import pytest

from src.trabajos_practicos.entities.ports.comisiones_port import DatosDeComision
from src.trabajos_practicos.entities.trabajo_practico import ContenidoDeEntrega, TrabajoPractico
from src.trabajos_practicos.interface_adapters.presenters.trabajo_practico_presenter import (
    presentar_detalle,
    presentar_resumen,
)
from src.trabajos_practicos.use_cases.detalle_de_trabajo import DetalleDeTrabajo
from tests.unit.trabajos_practicos._fakes import AHORA

pytestmark = pytest.mark.historia("US-14.1.1")


def test_detalle_y_resumen():
    martes, lunes, borrada = uuid4(), uuid4(), uuid4()
    trabajo = TrabajoPractico.definir(uuid4(), "TP", uuid4(), AHORA)
    entrega = trabajo.agregar_entrega(ContenidoDeEntrega.crear("Propuesta", "Ver", ["A", "B"]))
    for comision in (martes, lunes, borrada):
        trabajo.aplicar_a(comision)
    trabajo.anular_entrega(entrega.id, martes, uuid4(), AHORA)
    datos = {
        martes: DatosDeComision(martes, trabajo.materia_id, "Martes", False),
        lunes: DatosDeComision(lunes, trabajo.materia_id, "Lunes", True),
    }

    salida = presentar_detalle(DetalleDeTrabajo(trabajo, "Software", datos))
    resumen = presentar_resumen(trabajo)

    assert (salida.materia_nombre, salida.pesos.entregas) == ("Software", 70)
    assert [c.texto for c in salida.entregas[0].criterios] == ["A", "B"]
    assert [(a.horario, a.abierta, a.entregas_anuladas) for a in salida.aplicaciones] == [
        ("", False, []),
        ("Lunes", True, []),
        ("Martes", False, [entrega.id]),
    ]
    assert (resumen.cantidad_entregas, resumen.comisiones_ids) == (1, [martes, lunes, borrada])
