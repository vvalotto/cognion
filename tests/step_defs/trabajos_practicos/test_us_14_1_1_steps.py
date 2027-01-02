"""Steps BDD de `US-14.1.1`: definir el trabajo práctico, sus entregas y sus rúbricas."""

from __future__ import annotations

import asyncio
import uuid
from collections.abc import Iterator
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from src.shared.entities.tipo_perfil import TipoPerfil
from tests.integration.inc6._helpers import headers_de
from tests.integration.trabajos_practicos._api import (
    ENTREGAS,
    RUTA,
    Catedra,
    ejecutar,
    fijar_rubrica,
    limpiar,
    pedir,
    valor,
)

pytestmark = pytest.mark.historia("US-14.1.1")

scenarios("../../features/trabajos_practicos/US-14.1.1-definir-trabajo-practico.feature")

ADMIN = headers_de(uuid.uuid4(), TipoPerfil.ADMINISTRADOR)


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture
def ctx() -> Iterator[dict[str, Any]]:
    """Estado del escenario, con la base vacía antes y después."""
    run(limpiar())
    yield {"catedra": run(Catedra.crear())}
    run(limpiar())


def _pedir(ctx, metodo, ruta="", **cuerpo):
    ctx["respuesta"] = run(ctx["catedra"].pedir(metodo, ruta, **cuerpo))


def _ver(ctx):
    return run(ctx["catedra"].ver(ctx["tp"]["id"]))


@given("una comisión mía sin trabajo práctico")
def comision_sin_trabajo(ctx):
    ctx["a"] = run(ctx["catedra"].comision())


@given("un trabajo práctico en mi comisión")
def trabajo_en_mi_comision(ctx):
    comision_sin_trabajo(ctx)
    ctx["tp"] = run(ctx["catedra"].trabajo(ctx["a"]))


@given("un trabajo práctico aplicado a dos comisiones")
def trabajo_en_dos(ctx):
    trabajo_en_mi_comision(ctx)
    ctx["b"] = run(ctx["catedra"].comision("Martes 8 h"))
    _pedir(ctx, "POST", f"/{ctx['tp']['id']}/aplicaciones", comision_id=ctx["b"])
    assert ctx["respuesta"].status_code == 201


@given("la rúbrica de su primera entrega quedó fija")
def rubrica_fija(ctx):
    run(fijar_rubrica(ctx["tp"]["entregas"][0]["id"]))


@given("un trabajo práctico de otra cursada con las rúbricas fijas y una entrega anulada")
def trabajo_de_otra_cursada(ctx):
    trabajo_en_mi_comision(ctx)
    for entrega in ctx["tp"]["entregas"]:
        run(fijar_rubrica(entrega["id"]))
    anular(ctx)
    ctx["original"] = _ver(ctx)


@when("lo defino con tres entregas")
def definir(ctx):
    ctx["tp"] = run(ctx["catedra"].trabajo(ctx["a"]))


@when("cambio los pesos a 60, 20 y 10")
def cambiar_pesos(ctx):
    pesos = {"entregas": 60, "oral": 20, "material": 10}
    _pedir(ctx, "PATCH", f"/{ctx['tp']['id']}", pesos=pesos)


@when("agrego una entrega sin criterios")
def entrega_sin_criterios(ctx):
    _pedir(ctx, "POST", f"/{ctx['tp']['id']}/entregas", nombre="Cierre", criterios=[])


@when("cambio un criterio de la primera entrega")
def cambiar_criterio(ctx):
    ruta = f"/{ctx['tp']['id']}/entregas/{ctx['tp']['entregas'][0]['id']}"
    _pedir(ctx, "PUT", ruta, nombre="Propuesta", criterios=["Alcance"])


@when("anulo la primera entrega en una comisión")
@when("la vuelvo a anular en la misma comisión")
def anular(ctx):
    ruta = f"/{ctx['tp']['id']}/aplicaciones/{ctx['a']}/anulaciones"
    _pedir(ctx, "POST", ruta, entrega_id=ctx["tp"]["entregas"][0]["id"])


@when("lo copio a una comisión nueva")
def copiar(ctx):
    ctx["nueva"] = run(ctx["catedra"].comision("Cursada nueva"))
    _pedir(ctx, "POST", f"/{ctx['tp']['id']}/copias", comision_id=ctx["nueva"])


@when(parsers.parse("lo aplico a una comisión {estado}"))
def aplicar(ctx, estado):
    catedra = ctx["catedra"]
    opciones: dict[str, dict[str, Any]] = {
        "de otra materia": {"materia_id": str(uuid.uuid4())},
        "cerrada": {"cerrada": True},
        "deshabilitada": {"activa": False},
        "que ya tiene uno": {},
        "de otro docente": {"mia": False},
    }
    destino = str(uuid.uuid4())
    if estado != "inexistente":
        destino = run(catedra.comision("Destino", **opciones[estado]))
    if estado == "que ya tiene uno":
        run(catedra.trabajo(destino, entregas=0))
    _pedir(ctx, "POST", f"/{ctx['tp']['id']}/aplicaciones", comision_id=destino)


@when("llegan a la vez dos pedidos para definirlo")
def dos_a_la_vez(ctx):
    async def ambos():
        pedidos = (
            ctx["catedra"].pedir("POST", comision_id=ctx["a"], nombre=nombre)
            for nombre in ("Uno", "Dos")
        )
        return await asyncio.gather(*pedidos)

    ctx["respuestas"] = run(ambos())


@when(parsers.parse("{quien} pide el trabajo práctico"))
def pide(ctx, quien):
    rol = {
        "un docente sin comisiones en ella": TipoPerfil.DOCENTE,
        "un estudiante": TipoPerfil.ESTUDIANTE,
        "un administrador": TipoPerfil.ADMINISTRADOR,
    }[quien]
    ctx["respuesta"] = run(pedir("GET", f"{RUTA}/{ctx['tp']['id']}", headers_de(uuid.uuid4(), rol)))


@when("el administrador elimina la comisión")
def eliminar_comision(ctx):
    ctx["respuesta"] = run(pedir("DELETE", f"/comisiones/{ctx['a']}", ADMIN))


@when("el administrador elimina la materia")
def eliminar_materia(ctx):
    # Sin comisiones, para que lo único que la use sea el trabajo práctico.
    run(ejecutar("DELETE FROM comision_docentes"))
    run(ejecutar("DELETE FROM comision"))
    ctx["respuesta"] = run(pedir("DELETE", f"/materias/{ctx['catedra'].materia_id}", ADMIN))


@then("veo las tres entregas en orden, con sus criterios")
def tres_entregas(ctx):
    vistas = [(e["nombre"], [c["texto"] for c in e["criterios"]]) for e in _ver(ctx)["entregas"]]
    assert vistas == [(e["nombre"], e["criterios"]) for e in ENTREGAS]


@then("los pesos son 70, 20 y 10")
def pesos_por_defecto(ctx):
    assert _ver(ctx)["pesos"] == {"entregas": 70, "oral": 20, "material": 10}


@then(parsers.re(r"recibo un error (?P<codigo>\d+)$"))
def error(ctx, codigo):
    assert ctx["respuesta"].status_code == int(codigo), ctx["respuesta"].text


@then(parsers.parse('recibo un error 409 con el código "{codigo}"'))
def error_con_codigo(ctx, codigo):
    assert ctx["respuesta"].status_code == 409
    assert ctx["respuesta"].json()["detail"]["codigo"] == codigo


@then("en las dos comisiones se ve el criterio nuevo")
def criterio_nuevo(ctx):
    for comision_id in (ctx["a"], ctx["b"]):
        lista = run(ctx["catedra"].pedir("GET", f"?comision_id={comision_id}")).json()
        visto = run(ctx["catedra"].ver(lista[0]["id"]))
        assert [c["texto"] for c in visto["entregas"][0]["criterios"]] == ["Alcance"]


@then("en esa comisión figura anulada y en la otra sigue vigente")
def anulada_en_una(ctx):
    anuladas = {a["comision_id"]: a["entregas_anuladas"] for a in _ver(ctx)["aplicaciones"]}
    assert anuladas == {ctx["a"]: [ctx["tp"]["entregas"][0]["id"]], ctx["b"]: []}


@then("la copia se puede editar y no tiene entregas anuladas")
def copia_editable(ctx):
    copia = ctx["respuesta"].json()
    assert copia["id"] != ctx["original"]["id"]
    assert not any(e["rubrica_fija"] for e in copia["entregas"])
    assert [a["entregas_anuladas"] for a in copia["aplicaciones"]] == [[]]
    ruta = f"/{copia['id']}/entregas/{copia['entregas'][0]['id']}"
    _pedir(ctx, "PUT", ruta, nombre="Otra", criterios=["Nuevo"])
    assert ctx["respuesta"].status_code == 200


@then("el original no cambia")
def original_igual(ctx):
    assert _ver(ctx) == ctx["original"]


@then("se acepta uno solo y el otro recibe un error 409")
def uno_solo(ctx):
    assert sorted(r.status_code for r in ctx["respuestas"]) == [201, 409]
    assert run(valor("SELECT count(*) FROM trabajo_practico")) == 1


@then("la comisión queda deshabilitada y el trabajo se conserva")
def comision_deshabilitada(ctx):
    assert ctx["respuesta"].is_success
    assert run(valor("SELECT activa FROM comision WHERE id = :id", id=ctx["a"])) is False
    assert run(valor("SELECT count(*) FROM trabajo_practico")) == 1


@then("la materia queda deshabilitada y el trabajo se conserva")
def materia_deshabilitada(ctx):
    assert ctx["respuesta"].is_success
    consulta = "SELECT activa FROM materia WHERE id = :id"
    assert run(valor(consulta, id=ctx["catedra"].materia_id)) is False
    assert run(valor("SELECT count(*) FROM trabajo_practico")) == 1
