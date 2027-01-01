"""Steps BDD de `US-14.3.3`: las notas que ve el estudiante."""

from __future__ import annotations

import asyncio
import uuid
from collections.abc import Iterator
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from src.shared.entities.tipo_perfil import TipoPerfil
from tests.integration.inc6._helpers import headers_de
from tests.integration.trabajos_practicos._api import Aula, Catedra, ejecutar, limpiar, pedir

pytestmark = pytest.mark.historia("US-14.3.3")

scenarios("../../features/trabajos_practicos/US-14.3.3-notas-del-estudiante.feature")


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture
def ctx() -> Iterator[dict[str, Any]]:
    """Estado del escenario, con la base vacía antes y después."""
    run(limpiar())
    yield {}
    run(limpiar())


def _pedir(ctx, ruta=""):
    ana = headers_de(uuid.UUID(ctx["aula"].ana), TipoPerfil.ESTUDIANTE)
    return run(pedir("GET", f"/mis-trabajos-practicos{ruta}", ana))


@given('soy Ana, del Grupo 1, y los docentes confirmaron un 7,00 en "Diseño"')
def confirmada(ctx):
    aula = ctx["aula"] = run(Aula.crear())
    run(aula.confirmar_con("alcanzado"))
    run(aula.confirmar_con("alcanzado", quien=aula.laura))


@given("la entrega está cerrada")
def cerrada(ctx):
    assert run(ctx["aula"].cerrar("7.00")).status_code == 200


@given("la reabren")
def reabierta(ctx):
    assert run(ctx["aula"].reabrir()).status_code == 200


@given("curso otra materia con trabajo práctico")
def otra_materia(ctx):
    catedra = run(Catedra.crear("Gestión de Proyectos"))
    comision = run(catedra.comision("Martes 8 h"))
    run(catedra.trabajo(comision, entregas=1))
    run(
        ejecutar(
            "INSERT INTO inscripcion (estudiante_id, comision_id, estado, inscripta_en)"
            " VALUES (:ana, :comision, 'activa', now())",
            ana=ctx["aula"].ana,
            comision=comision,
        )
    )


@when("miro mi trabajo")
def miro(ctx):
    respuesta = _pedir(ctx, f"/{ctx['aula'].trabajo['id']}")
    assert respuesta.status_code == 200, respuesta.text
    ctx["mio"] = respuesta.json()


@when("pido el trabajo de otra comisión")
def ajeno(ctx):
    catedra = ctx["aula"].catedra
    trabajo = run(catedra.trabajo(run(catedra.comision("Martes 8 h")), entregas=1))
    ctx["respuesta"] = _pedir(ctx, f"/{trabajo['id']}")


@when("pido mis trabajos")
def mis_trabajos(ctx):
    ctx["lista"] = _pedir(ctx).json()


def _entrega(ctx, nombre):
    return next(e for e in ctx["mio"]["entregas"] if e["nombre"] == nombre)


@then(parsers.parse('"{nombre}" está "{estado}" con {nota}'))
def con_nota(ctx, nombre, estado, nota):
    entrega = _entrega(ctx, nombre)
    assert (entrega["estado"], entrega["nota"]["valor"]) == (estado, nota)


@then(parsers.parse('"{nombre}" está "{estado}" y sin nota'))
def sin_nota(ctx, nombre, estado):
    entrega = _entrega(ctx, nombre)
    assert (entrega["estado"], entrega["nota"]) == (estado, None)
    assert all(criterio["nota"] is None for criterio in entrega["criterios"])


@then("veo la nota de sus 2 criterios")
def criterios(ctx):
    notas = [criterio["nota"]["valor"] for criterio in _entrega(ctx, "Diseño")["criterios"]]
    assert notas == ["7.00", "7.00"]


@then("no tengo promedio")
def sin_promedio(ctx):
    assert (ctx["mio"]["promedio"], ctx["mio"]["entregas_con_nota"]) == (None, 0)


@then("recibo un 404")
def no_existe(ctx):
    assert ctx["respuesta"].status_code == 404


@then("recibo 2")
def dos(ctx):
    assert len(ctx["lista"]) == 2
