"""Steps BDD de `US-14.3.1`: evaluar la entrega final y cerrar la nota final."""

from __future__ import annotations

import asyncio
from collections.abc import Iterator
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from tests.integration.trabajos_practicos._api import RUTA, Aula, ejecutar, limpiar, pedir

pytestmark = pytest.mark.historia("US-14.3.1")

scenarios("../../features/trabajos_practicos/US-14.3.1-nota-final.feature")

VALORES = {"7,00": ("alcanzado",), "10,00": ("superado",)}


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture
def ctx() -> Iterator[dict[str, Any]]:
    """Estado del escenario, con la base vacía antes y después."""
    run(limpiar())
    yield {}
    run(limpiar())


@given("el Grupo 1, con Ana, que evaluamos Laura y yo")
def grupo(ctx):
    ctx["aula"] = run(Aula.crear())


@given("una sola entrega que cuenta")
def una_entrega(ctx):
    run(ctx["aula"].dejar_una_entrega())


# --- Cargar ---


@given("la entrega está cerrada con 7,75")
def entrega_con_775(ctx):
    aula = ctx["aula"]
    run(aula.confirmar_con("alcanzado"))
    run(aula.confirmar_con("alcanzado", "superado", quien=aula.laura))
    assert run(aula.cerrar("7.75")).status_code == 200


@given("la entrega está cerrada con 7,00")
def entrega_con_7(ctx):
    run(ctx["aula"].confirmar_con("alcanzado"))
    assert run(ctx["aula"].cerrar("7.00")).status_code == 200


@given(parsers.parse("los pesos son {entregas:d}, {oral:d} y {material:d}"))
def pesos(ctx, entregas, oral, material):
    respuesta = _cambiar_pesos(ctx, entregas=entregas, oral=oral, material=material)
    assert respuesta.status_code == 200, respuesta.text


def _cambiar_pesos(ctx, **nuevos):
    aula = ctx["aula"]
    return run(aula.catedra.pedir("PATCH", f"/{aula.trabajo['id']}", pesos=nuevos))


@given(parsers.parse('el material es "{valor}"'))
def material(ctx, valor):
    run(ctx["aula"].cargar("PUT", "/material", {"valor": valor}))


@when(parsers.parse('cambio el material a "{valor}"'))
def cambio_material(ctx, valor):
    ctx["respuesta"] = run(ctx["aula"].final("PUT", "/material", {"valor": valor}))


@given(parsers.parse("le puse {nota:d} al oral de Ana"))
@when(parsers.parse("le pongo {nota:d} al oral de Ana"))
def mi_oral(ctx, nota):
    aula = ctx["aula"]
    ctx["final"] = run(aula.cargar("PUT", f"/orales/{aula.ana}", {"nota": nota}))


@given(parsers.parse("Laura le puso {nota:d} al oral de Ana"))
@when(parsers.parse("Laura le pone {nota:d} al oral de Ana"))
def oral_de_laura(ctx, nota):
    aula = ctx["aula"]
    run(aula.cargar("PUT", f"/orales/{aula.ana}", {"nota": nota}, quien=aula.laura))


@when("marco que Ana no se presentó al oral")
def ausente(ctx):
    ctx["final"] = run(ctx["aula"].cargar("PUT", f"/ausencias/{ctx['aula'].ana}"))


@when("quito la ausencia de Ana")
def presente(ctx):
    ctx["final"] = run(ctx["aula"].cargar("DELETE", f"/ausencias/{ctx['aula'].ana}"))


@given("está todo cargado y Ana tiene 8")
def todo_cargado(ctx):
    entrega_con_7(ctx)
    material(ctx, "superado")
    mi_oral(ctx, 8)
    assert _ana(ctx)["nota"]["valor"] == 8


@given("la nota final del Grupo 1 está cerrada")
def final_cerrada(ctx):
    todo_cargado(ctx)
    assert run(ctx["aula"].cerrar_final(ana=8)).status_code == 200


# --- Cambio de grupo ---


@given("Ana pasó al Grupo 2, que después cerró la entrega con 10,00")
def ana_cambia(ctx):
    aula = ctx["aula"]
    _sumar_a_dora(aula)
    cuerpo = {"estudiante_id": aula.ana, "grupo_destino_id": aula.ajeno}
    respuesta = run(pedir("POST", f"/grupos/{aula.grupo}/cambios-de-grupo", aula.yo, json=cuerpo))
    assert respuesta.status_code == 200, respuesta.text
    run(aula.confirmar_con("superado", quien=aula.laura, grupo=aula.ajeno))
    respuesta = run(aula.cerrar("10.00", quien=aula.laura, grupo=aula.ajeno))
    assert respuesta.status_code == 200


def _sumar_a_dora(aula, grupo=None):
    """Otra integrante, puesta en la base: con evaluaciones ya no se suman por la API."""
    dora = run(aula.catedra.estudiante(aula.comision, "Dora"))
    run(
        ejecutar(
            "INSERT INTO trabajo_practico_integrante (grupo_id, estudiante_id, comision_id)"
            " VALUES (:g, :e, :c)",
            g=grupo or aula.grupo,
            e=dora,
            c=aula.comision,
        )
    )


@given("Laura cargó el oral de Ana y el material en el Grupo 2")
def laura_carga(ctx):
    aula = ctx["aula"]
    donde = {"quien": aula.laura, "grupo": aula.ajeno}
    run(aula.cargar("PUT", "/material", {"valor": "superado"}, **donde))
    ctx["final"] = run(aula.cargar("PUT", f"/orales/{aula.ana}", {"nota": 8}, **donde))


@then(parsers.parse('las entregas de Ana en el Grupo 2 aportan "{aporte}"'))
def aportan(ctx, aporte):
    assert _ana(ctx)["nota"]["calculo"]["entregas"] == aporte


# --- Mirar ---


def _ana(ctx):
    return next(e for e in ctx["final"]["estudiantes"] if e["nombre"] == "Ana")


@when("miro la entrega final")
def miro(ctx):
    respuesta = run(ctx["aula"].final())
    assert respuesta.status_code == 200, respuesta.text
    ctx["final"] = respuesta.json()


@then(parsers.parse('el total de Ana es "{total}", la nota es {nota:d} y el nivel "{nivel}"'))
def la_nota(ctx, total, nota, nivel):
    visto = _ana(ctx)["nota"]
    assert (visto["calculo"]["total"], visto["valor"], visto["nivel"]) == (total, nota, nivel)


@then(parsers.parse('la nota de Ana es {nota:d}, "{nivel}", sin cálculo'))
def nota_sin_calculo(ctx, nota, nivel):
    assert _ana(ctx)["nota"] == {"valor": nota, "nivel": nivel, "calculo": None}


@then(parsers.parse('a Ana le falta "{que}" y no tiene nota'))
def le_falta(ctx, que):
    ana = _ana(ctx)
    assert (", ".join(ana["falta"]), ana["nota"]) == (que, None)


@then("sé que Laura puso su nota, pero no la veo ni veo el cálculo")
def no_la_veo(ctx):
    ana = _ana(ctx)
    assert [(o["nombre"], o["nota"]) for o in ana["otros_orales"]] == [("Laura", None)]
    assert (ana["nota"], ana["nota_oculta"]) == (None, True)
    assert "oral_puesto" not in str(ctx["final"])


@then("veo que Laura puso 6 y la nota de Ana")
def la_veo(ctx):
    ana = _ana(ctx)
    assert [o["nota"] for o in ana["otros_orales"]] == [6]
    assert ana["nota"]["calculo"]["oral"] == "1.40"


# --- Cerrar y reabrir ---


@when(parsers.parse("cierro la nota final con {nota:d} para Ana"))
def cierro(ctx, nota):
    ctx["respuesta"] = run(ctx["aula"].cerrar_final(ana=nota))


@when("reabro la nota final")
def reabro(ctx):
    ctx["respuesta"] = run(ctx["aula"].final("POST", "/reapertura"))


@then(parsers.parse('la nota final está "{estado}" y la cerré yo'))
def cerrada_por_mi(ctx, estado):
    la_final_esta(ctx, estado)
    assert ctx["final"]["cerrada_por"] == "docente"


@then(parsers.parse('la nota final está "{estado}"'))
def la_final_esta(ctx, estado):
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text
    miro(ctx)
    assert ctx["final"]["estado"] == estado


@then("el historial guarda que la nota de Ana pasó de 8 a 7")
def historial(ctx):
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text
    notas = [
        (c["estudiante"], c["anterior"], c["nuevo"])
        for c in ctx["respuesta"].json()["historial"]
        if c["hecho"] == "nota_guardada"
    ]
    assert notas == [("Ana", "", "8"), ("Ana", "8", "7")]


@then(parsers.parse('recibo un {codigo:d} "{motivo}"'))
def rechazo(ctx, codigo, motivo):
    respuesta = ctx["respuesta"]
    assert (respuesta.status_code, respuesta.json()["detail"]["codigo"]) == (codigo, motivo)


@then(parsers.re(r"recibo un (?P<codigo>\d+)$"))
def rechazo_sin_codigo(ctx, codigo):
    assert ctx["respuesta"].status_code == int(codigo)


@then(parsers.parse('dice que a "{quien}" le falta "{que}"'))
def dice_que_falta(ctx, quien, que):
    pendientes = ctx["respuesta"].json()["detail"]["pendientes"]
    assert [(p["estudiante"], ", ".join(p["falta"])) for p in pendientes] == [(quien, que)]


# --- Lo que no se puede con la nota final cerrada ---


@when("intento cambiar los pesos")
def intento_pesos(ctx):
    ctx["respuesta"] = _cambiar_pesos(ctx, entregas=60, oral=30, material=10)


@when("intento agregar una entrega")
def intento_agregar(ctx):
    aula = ctx["aula"]
    ruta = f"/{aula.trabajo['id']}/entregas"
    cuerpo = {"nombre": "Otra", "consigna": "", "criterios": ["Uno"]}
    ctx["respuesta"] = run(aula.catedra.pedir("POST", ruta, **cuerpo))


@when("intento anular la entrega")
def intento_anular(ctx):
    aula = ctx["aula"]
    ruta = f"{RUTA}/{aula.trabajo['id']}/aplicaciones/{aula.comision}/anulaciones"
    ctx["respuesta"] = run(pedir("POST", ruta, aula.yo, json={"entrega_id": aula.entrega}))


@when("intento pasar a Bruno al Grupo 1")
def intento_cambiar(ctx):
    aula = ctx["aula"]
    _sumar_a_dora(aula, aula.ajeno)
    cuerpo = {"estudiante_id": aula.bruno, "grupo_destino_id": aula.grupo}
    ctx["respuesta"] = run(
        pedir("POST", f"/grupos/{aula.ajeno}/cambios-de-grupo", aula.yo, json=cuerpo)
    )


@when("intento reabrir la entrega del Grupo 1")
def intento_reabrir(ctx):
    ctx["respuesta"] = run(ctx["aula"].reabrir())


@then(parsers.parse('el mensaje nombra al "{grupo}"'))
def nombra(ctx, grupo):
    assert grupo in ctx["respuesta"].json()["detail"]["mensaje"]


@given("la comisión está cerrada")
def comision_cerrada(ctx):
    run(ejecutar("UPDATE comision SET cerrada = true WHERE id = :c", c=ctx["aula"].comision))
