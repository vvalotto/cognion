"""Steps BDD de `US-RT-11`: limpieza de hallazgos menores de CodeGuard (`@backend`).

Cada escenario reusa la guarda de `tests/unit/transversal/test_limpieza_codeguard.py`. El último
usa la instantánea de OpenAPI: si la limpieza cambiara una respuesta o una descripción, difiere.
"""

from __future__ import annotations

import json

import pytest
from pytest_bdd import given, scenarios, then, when

from src.app import app
from tests.unit.transversal import test_limpieza_codeguard as guarda
from tests.unit.transversal.test_limpieza_codeguard import RAIZ

pytestmark = pytest.mark.historia("US-RT-11")

scenarios("../../features/transversal/US-RT-11-limpieza-codeguard.feature")


@given("el código sin uso identificado en la revisión")
@given("el código de la aplicación")
@given("la configuración de ruff")
@given("la validación de la configuración y el listado de cuentas")
@given("la descripción de la API publicada antes de la limpieza")
def _contexto() -> None:
    """Sin preparación: todo se lee de los archivos del repositorio."""


@when("se verifica el código de la aplicación")
@when("se mide la longitud de cada línea")
@when("se lee qué reglas se aplican a src y a tests")
@when("se mide su complejidad ciclomática")
@when("se la compara con la de la aplicación limpia")
def _accion() -> None:
    """La verificación está en el `then`, que es lo que falla si algo cambió."""


@then("no queda ninguna referencia a lo borrado")
def _sin_referencias() -> None:
    guarda.test_no_queda_codigo_sin_uso()
    guarda.test_a_evento_almacenado_esta_una_sola_vez_en_analytics()


@then(
    "ninguna supera los 100 caracteres, salvo los imports de ruta larga y la descripción de la API"
)
def _lineas() -> None:
    guarda.test_ninguna_linea_de_src_supera_los_100_caracteres()


@then("la longitud de línea se vigila en src y se exceptúan los tests y los scripts")
def _ruff() -> None:
    guarda.test_ruff_vigila_la_longitud_de_linea_en_src()


@then("ninguna supera 10")
def _complejidad() -> None:
    guarda.test_las_dos_funciones_complejas_bajan_a_10_o_menos()


@then("es idéntica")
def _api_identica() -> None:
    instantanea = RAIZ / "tests" / "unit" / "inc12" / "golden" / "openapi.json"
    esperado = json.loads(instantanea.read_text(encoding="utf-8"))
    assert app.openapi() == esperado
