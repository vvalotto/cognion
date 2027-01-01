"""Steps BDD de `US-14.3.2`: el resumen de la comisión, su PDF y lo que falta cerrar."""

from __future__ import annotations

import asyncio
import io
import re
import uuid
from collections.abc import Iterator
from typing import Any

import pytest
from pypdf import PdfReader
from pytest_bdd import given, parsers, scenarios, then, when

from src.shared.entities.tipo_perfil import TipoPerfil
from tests.integration.inc6._helpers import headers_de
from tests.integration.trabajos_practicos._api import RUTA, Aula, ejecutar, limpiar, pedir

pytestmark = pytest.mark.historia("US-14.3.2")

scenarios("../../features/trabajos_practicos/US-14.3.2-resumen.feature")


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture
def ctx() -> Iterator[dict[str, Any]]:
    """Estado del escenario, con la base vacía antes y después."""
    run(limpiar())
    yield {}
    run(limpiar())


def _resumen(ctx, que="resumen", quien=None):
    aula = ctx["aula"]
    ruta = f"{RUTA}/{aula.trabajo['id']}/comisiones/{aula.comision}/{que}"
    return run(pedir("GET", ruta, quien or aula.yo))


@given("una comisión con dos grupos, y el Grupo 1 con una entrega cerrada con 7,00")
def comision(ctx):
    aula = ctx["aula"] = run(Aula.crear())
    run(aula.confirmar_con("alcanzado"))
    assert run(aula.cerrar("7.00")).status_code == 200


@given("la entrega cerrada se anula")
def anulada(ctx):
    run(ctx["aula"].anular())


@given("la comisión está cerrada")
def comision_cerrada(ctx):
    run(ejecutar("UPDATE comision SET cerrada = true WHERE id = :id", id=ctx["aula"].comision))


@when("miro el resumen")
def miro(ctx):
    respuesta = _resumen(ctx)
    assert respuesta.status_code == 200, respuesta.text
    ctx["resumen"] = respuesta.json()


@when("descargo el PDF")
def descargo(ctx):
    respuesta = _resumen(ctx, "resumen.pdf")
    assert respuesta.status_code == 200
    hojas = PdfReader(io.BytesIO(respuesta.content)).pages
    ctx["pdf"] = re.sub(r"\s+", " ", " ".join(hoja.extract_text() for hoja in hojas))


@when("pregunto qué falta")
def pregunto(ctx):
    aula = ctx["aula"]
    respuesta = run(pedir("GET", f"{RUTA}/comisiones/{aula.comision}/pendientes", aula.yo))
    ctx["pendientes"] = {p["nombre"]: p["grupos"] for p in respuesta.json()}


@when("un estudiante del Grupo 1 pide el resumen")
def estudiante(ctx):
    quien = headers_de(uuid.UUID(ctx["aula"].ana), TipoPerfil.ESTUDIANTE)
    ctx["respuesta"] = _resumen(ctx, quien=quien)


@when("un docente de otra comisión pide el resumen")
def docente_ajeno(ctx):
    catedra = ctx["aula"].catedra
    otra = run(catedra.comision("Martes 8 h", mia=False))
    vecino = uuid.UUID(run(catedra.otro_docente(otra, "Vecino")))
    ctx["respuesta"] = _resumen(ctx, quien=headers_de(vecino, TipoPerfil.DOCENTE))


@then(parsers.parse('el Grupo 1 tiene 7,00, "{nivel}"'))
def grupo_1(ctx, nivel):
    casillero = ctx["resumen"]["grupos"][0]["casilleros"][1]
    assert casillero == {"estado": "cerrada", "nota": {"valor": "7.00", "nivel": nivel}}


@then(parsers.parse('el Grupo 2 figura "{estado}", sin nota'))
def grupo_2(ctx, estado):
    casilleros = ctx["resumen"]["grupos"][1]["casilleros"]
    assert casilleros == [{"estado": estado, "nota": None}] * 2


@then("hay 1 entrega cerrada de 4, con promedio 7,00")
def una_cerrada(ctx):
    _comprobar_totales(ctx, 1, 4, "7.00")


@then("hay 0 entregas cerradas de 2, sin promedio")
def ninguna_cerrada(ctx):
    _comprobar_totales(ctx, 0, 2, None)


def _comprobar_totales(ctx, cerradas, todas, promedio):
    totales = ctx["resumen"]["totales"]
    visto = totales["entregas_cerradas"], totales["entregas"], totales["promedio"]
    assert visto == (cerradas, todas, promedio)


@then("el PDF dice lo mismo de cada grupo")
def mismo_pdf(ctx):
    for grupo in ctx["resumen"]["grupos"]:
        celdas = [
            c["nota"]["valor"].replace(".", ",") if c["nota"] else c["estado"].replace("_", " ")
            for c in grupo["casilleros"]
        ]
        promedio = (grupo["promedio"] or "—").replace(".", ",")
        assert " ".join([grupo["nombre"], *celdas, promedio]) in ctx["pdf"]


@then('faltan 2 grupos en "Propuesta", 1 en "Diseño" y 2 en "Nota final"')
def que_falta(ctx):
    assert ctx["pendientes"] == {"Propuesta": 2, "Diseño": 1, "Nota final": 2}


@then("la comisión se puede cerrar")
def se_puede_cerrar(ctx):
    aula = ctx["aula"]
    assert run(pedir("POST", f"/comisiones/{aula.comision}/cerrar", aula.yo)).status_code == 200


@then("recibe un 403")
def sin_permiso(ctx):
    assert ctx["respuesta"].status_code == 403
