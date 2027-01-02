"""Steps BDD de `US-14.1.2`: armar los grupos y repartirlos entre los docentes."""

from __future__ import annotations

import asyncio
import re
import uuid
from collections.abc import Iterator
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from src.shared.entities.tipo_perfil import TipoPerfil
from tests.integration.inc6._helpers import headers_de
from tests.integration.trabajos_practicos._api import (
    Catedra,
    ejecutar,
    limpiar,
    pedir,
    valor,
)

pytestmark = pytest.mark.historia("US-14.1.2")

scenarios("../../features/trabajos_practicos/US-14.1.2-grupos-y-reparto.feature")

ADMIN = headers_de(uuid.uuid4(), TipoPerfil.ADMINISTRADOR)
NOMBRES = ("Ana", "Bruno", "Carla", "Diego", "Elena", "Fabio")
LISTA = r"(?P<nombres>[A-Z]\w+(?:, [A-Z]\w+)*(?: y [A-Z]\w+)?)"


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture
def ctx() -> Iterator[dict[str, Any]]:
    """Estado del escenario, con la base vacía antes y después."""
    run(limpiar())
    yield {"catedra": run(Catedra.crear())}
    run(limpiar())


def _pedir(ctx, metodo, ruta, **cuerpo):
    ctx["respuesta"] = run(pedir(metodo, ruta, ctx["catedra"].docente, json=cuerpo or None))
    return ctx["respuesta"]


def _ids(ctx, nombres):
    return [ctx["personas"][n] for n in re.split(", | y ", nombres)]


def _ver(ctx):
    respuesta = run(pedir("GET", ctx["ruta"], ctx["catedra"].docente))
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def _grupo_de(ctx, nombre):
    """El grupo donde figura, aunque se haya dado de baja."""
    return run(
        valor(
            "SELECT grupo_id FROM trabajo_practico_integrante WHERE estudiante_id = :id",
            id=ctx["personas"][nombre],
        )
    )


def _nombres(personas):
    return [p["nombre"] for p in personas]


@given("un trabajo práctico en mi comisión con seis estudiantes")
def trabajo_con_estudiantes(ctx):
    async def preparar():
        catedra = ctx["catedra"]
        ctx["comision"] = await catedra.comision()
        ctx["tp"] = await catedra.trabajo(ctx["comision"])
        ctx["personas"] = {n: await catedra.estudiante(ctx["comision"], n) for n in NOMBRES}
        ctx["personas"]["la otra docente"] = await catedra.otro_docente(ctx["comision"])

    run(preparar())
    ctx["ruta"] = f"/trabajos-practicos/{ctx['tp']['id']}/comisiones/{ctx['comision']}/grupos"


@given(parsers.re(f"un grupo con {LISTA}$"))
def grupo_con(ctx, nombres):
    assert armo(ctx, nombres).status_code == 201


@given("un grupo con Ana, evaluado por los dos docentes de la comisión")
def grupo_evaluado(ctx):
    grupo_con(ctx, "Ana")
    asigno_a_los_dos(ctx)


@given(parsers.re(r"(?P<nombre>\w+) dejó la comisión"))
@when(parsers.re(r"(?P<nombre>\w+) dejó la comisión"))
def deja_la_comision(ctx, nombre):
    _inscripcion(ctx, nombre, "de_baja")


@when("Bruno vuelve a la comisión")
def vuelve(ctx):
    _inscripcion(ctx, "Bruno", "activa")


def _inscripcion(ctx, nombre, estado):
    sql = "UPDATE inscripcion SET estado = :estado WHERE estudiante_id = :id"
    run(ejecutar(sql, estado=estado, id=ctx["personas"][nombre]))


@given("la otra docente ya no está en la comisión")
def la_otra_se_va(ctx):
    sql = "DELETE FROM comision_docentes WHERE docente_id = :id"
    run(ejecutar(sql, id=ctx["personas"]["la otra docente"]))


@given("mi comisión está cerrada")
def comision_cerrada(ctx):
    run(ejecutar("UPDATE comision SET cerrada = true"))


@when(parsers.re(f"armo un grupo con {LISTA}$"))
def armo(ctx, nombres):
    return _pedir(ctx, "POST", ctx["ruta"], estudiantes_ids=_ids(ctx, nombres))


@when("armo un grupo sin estudiantes")
def armo_vacio(ctx):
    _pedir(ctx, "POST", ctx["ruta"], estudiantes_ids=[])


@when("armo un grupo con alguien que no está inscripto")
def armo_con_ajeno(ctx):
    _pedir(ctx, "POST", ctx["ruta"], estudiantes_ids=[str(uuid.uuid4())])


@when(parsers.re(r"sumo a (?P<quien>\w+) al grupo de (?P<de>\w+)"))
def sumo(ctx, quien, de):
    ruta = f"/grupos/{_grupo_de(ctx, de)}/integrantes"
    _pedir(ctx, "POST", ruta, estudiantes_ids=_ids(ctx, quien))


@when(parsers.re(r"paso a (?P<quien>\w+) al grupo de (?P<de>\w+)"))
def paso(ctx, quien, de):
    _pedir(
        ctx,
        "POST",
        f"/grupos/{_grupo_de(ctx, quien)}/cambios-de-grupo",
        estudiante_id=ctx["personas"][quien],
        grupo_destino_id=str(_grupo_de(ctx, de)),
    )


@when("llegan a la vez dos pedidos para armar un grupo con Ana")
def dos_a_la_vez(ctx):
    async def ambos():
        cuerpo = {"estudiantes_ids": _ids(ctx, "Ana")}
        docente = ctx["catedra"].docente
        return await asyncio.gather(
            *(pedir("POST", ctx["ruta"], docente, json=cuerpo) for _ in range(2))
        )

    ctx["respuestas"] = run(ambos())


@when("asigno a los dos docentes al grupo de Ana")
def asigno_a_los_dos(ctx):
    dos = [str(ctx["catedra"].docente_id), ctx["personas"]["la otra docente"]]
    ruta = f"/grupos/{_grupo_de(ctx, 'Ana')}/docentes"
    assert _pedir(ctx, "PUT", ruta, docentes_ids=dos).status_code == 200


def _entrega(ctx, entrega_id=None):
    entrega_id = entrega_id or ctx["tp"]["entregas"][0]["id"]
    return f"/grupos/{_grupo_de(ctx, 'Ana')}/entregas/{entrega_id}/docentes"


@when("dejo solo a la otra docente en la primera entrega")
def cambio_puntual(ctx):
    _pedir(ctx, "PUT", _entrega(ctx), docentes_ids=[ctx["personas"]["la otra docente"]])


@when("quito el cambio de la primera entrega")
def quito_el_cambio(ctx):
    _pedir(ctx, "DELETE", _entrega(ctx))


@when("intento asignar a un docente de otra comisión")
def asignar_ajeno(ctx):
    otra = run(ctx["catedra"].comision("Otra", mia=False))
    ajeno = run(ctx["catedra"].otro_docente(otra))
    _pedir(ctx, "PUT", f"/grupos/{_grupo_de(ctx, 'Ana')}/docentes", docentes_ids=[ajeno])


@when("intento cambiar una entrega sin elegir docentes")
def puntual_sin_docentes(ctx):
    _pedir(ctx, "PUT", _entrega(ctx), docentes_ids=[])


@when("intento cambiar los docentes de una entrega anulada")
def puntual_anulada(ctx):
    tp, entrega = ctx["tp"]["id"], ctx["tp"]["entregas"][0]["id"]
    ruta = f"/trabajos-practicos/{tp}/aplicaciones/{ctx['comision']}/anulaciones"
    assert _pedir(ctx, "POST", ruta, entrega_id=entrega).status_code == 201
    cambio_puntual(ctx)


@when("intento cambiar los docentes de una entrega inexistente")
def puntual_inexistente(ctx):
    otra = ctx["personas"]["la otra docente"]
    _pedir(ctx, "PUT", _entrega(ctx, str(uuid.uuid4())), docentes_ids=[otra])


@when(parsers.parse("{quien} pide los grupos"))
def pide(ctx, quien):
    headers = headers_de(uuid.uuid4(), TipoPerfil.ESTUDIANTE)
    if quien != "un estudiante":
        vecina = run(ctx["catedra"].comision("Otra", mia=False))
        docente = uuid.UUID(run(ctx["catedra"].otro_docente(vecina)))
        headers = headers_de(docente, TipoPerfil.DOCENTE)
    ctx["respuesta"] = run(pedir("GET", ctx["ruta"], headers))


@when(parsers.parse("el administrador elimina la cuenta de {persona}"))
def eliminar_cuenta(ctx, persona):
    ctx["cuenta"] = ctx["personas"][persona]
    ctx["respuesta"] = run(pedir("DELETE", f"/usuarios/{ctx['cuenta']}", ADMIN))
    assert ctx["respuesta"].status_code < 300, ctx["respuesta"].text


@then(parsers.re(f'el "(?P<grupo>[^"]+)" lo integran {LISTA}$'))
def lo_integran(ctx, grupo, nombres):
    vistos = {g["nombre"]: _nombres(g["integrantes"]) for g in _ver(ctx)["grupos"]}
    assert vistos[grupo] == re.split(", | y ", nombres)


@then(parsers.re(f"quedan sin grupo {LISTA}$"))
def quedan_sin_grupo(ctx, nombres):
    assert _nombres(_ver(ctx)["sin_grupo"]) == re.split(", | y ", nombres)


@then(parsers.re(r'recibo un 409 "(?P<codigo>\w+)"(?: que nombra a (?P<nombre>\w+))?$'))
def conflicto(ctx, codigo, nombre):
    assert ctx["respuesta"].status_code == 409
    detalle = ctx["respuesta"].json()["detail"]
    assert detalle["codigo"] == codigo
    assert nombre is None or nombre in detalle["mensaje"]


@then(parsers.parse("la operación se rechaza con {codigo:d}"))
def rechazada(ctx, codigo):
    assert ctx["respuesta"].status_code == codigo, ctx["respuesta"].text


@then("uno solo se acepta")
def uno_solo(ctx):
    assert sorted(r.status_code for r in ctx["respuestas"]) == [201, 409]


@then("Ana está en un solo grupo")
def ana_en_uno(ctx):
    (grupo,) = _ver(ctx)["grupos"]
    assert _nombres(grupo["integrantes"]) == ["Ana"]


@then("en la primera entrega evalúa solo la otra docente")
def evalua_la_otra(ctx):
    (cambio,) = _ver(ctx)["grupos"][0]["cambios_por_entrega"]
    assert cambio["entrega_id"] == ctx["tp"]["entregas"][0]["id"]
    assert _nombres(cambio["docentes"]) == ["Otra Docente"]


@then("en las demás evalúan los dos")
def evaluan_los_dos(ctx):
    assert len(_ver(ctx)["grupos"][0]["docentes"]) == 2


@then("no hay cambios por entrega")
def sin_cambios(ctx):
    assert _ver(ctx)["grupos"][0]["cambios_por_entrega"] == []


@then("el historial dice qué se hizo, quién y cuándo")
def historial(ctx):
    sql = "SELECT hecho, docente_id, en FROM trabajo_practico_historial ORDER BY id"
    filas = run(ejecutar(sql)).all()
    assert [f.hecho for f in filas] == [
        "grupo_armado",
        "grupo_armado",
        "estudiantes_sumados",
        "estudiante_cambiado",
        "estudiante_cambiado",
        "docentes_cambiados",
    ]
    assert {f.docente_id for f in filas} == {ctx["catedra"].docente_id}
    assert all(f.en is not None for f in filas)


@then("la cuenta queda deshabilitada")
def deshabilitada(ctx):
    sql = "SELECT deshabilitada FROM usuario WHERE id = :id"
    assert run(valor(sql, id=ctx["cuenta"])) is True


@then("la cuenta ya no existe")
def ya_no_existe(ctx):
    assert run(valor("SELECT count(*) FROM usuario WHERE id = :id", id=ctx["cuenta"])) == 0
