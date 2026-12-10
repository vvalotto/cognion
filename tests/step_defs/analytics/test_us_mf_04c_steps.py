"""Steps BDD de `US-MF-04c`: parámetros del cálculo y vista previa (escenarios `@backend`).

Los escenarios `@frontend` los cubren `ParametrosDeCalculoComision.test.tsx` y
`ComisionDetalleDocente.test.tsx`.
"""

from __future__ import annotations

import asyncio
import io
import re
import uuid
from decimal import Decimal

import pytest
from pypdf import PdfReader
from pytest_bdd import given, parsers, scenario, then, when

from src.shared.entities.tipo_perfil import TipoPerfil
from tests.integration.analytics._resultado_final import (
    actividad_cerrada,
    cantidad_de_fotos,
    cerrar_comision,
    comision_con_docente,
    cuerpo_de_parametros,
    evaluacion_en_curso,
    evaluacion_finalizada,
    parametros_de_las_fotos,
    pedir,
    ruta_parametros,
    ruta_resultado,
    sembrar,
    sesion_finalizada,
    vaciar,
)
from tests.integration.inc6._helpers import crear_estudiantes, headers_de
from tests.step_defs.actividad_evaluativa._eliminacion_api import limpiar

pytestmark = pytest.mark.historia("US-MF-04c")

FEATURE = "../../features/analytics/US-MF-04c-parametros-del-calculo.feature"

ESCENARIOS_DE_BACKEND = [
    "Comisión sin parámetros guardados",
    "Guardar parámetros",
    "El cierre usa los parámetros guardados",
    "El reporte indica los parámetros usados",
    "No promediar las no realizadas",
    "No hizo ninguna evaluación y no se promedian",
    "Peso inválido",
    "Comisión cerrada",
    "Un cierre ya hecho no cambia",
    "Vista previa sin guardar",
    "Vista previa con una evaluación en curso",
    "Vista previa de una comisión sin estudiantes",
    "Docente no asignado",
]

for _nombre in ESCENARIOS_DE_BACKEND:

    @scenario(FEATURE, _nombre)
    def _escenario():  # pragma: no cover - lo ejecuta pytest-bdd
        pass

    _escenario.__name__ = "test_" + re.sub(r"\W+", "_", _nombre.lower())
    globals()[_escenario.__name__] = _escenario
del _escenario


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture(autouse=True)
def base_limpia():
    async def dejar_vacia() -> None:
        await vaciar()
        await limpiar()

    run(dejar_vacia())
    yield
    run(dejar_vacia())


@pytest.fixture
def context():
    return {}


def _numero(texto: str) -> float:
    return float(texto.replace(",", "."))


def _guardar(context, peso: float, cuenta_cero: bool = True):
    context["respuesta"] = run(
        pedir(
            "PUT",
            ruta_parametros(context["comision"]),
            context["docente"],
            cuerpo_de_parametros(peso, cuenta_cero),
        )
    )
    return context["respuesta"]


def _consultar(context, headers=None):
    return run(pedir("GET", ruta_parametros(context["comision"]), headers or context["docente"]))


def _prever(context, peso: float = 0.5, headers=None):
    return run(
        pedir(
            "POST",
            ruta_resultado(context["comision"], "/vista-previa"),
            headers or context["docente"],
            cuerpo_de_parametros(peso),
        )
    )


def _cerrar(context) -> None:
    run(cerrar_comision(context["comision"], context["docente"]))


def _resultado(context, sufijo: str = ""):
    respuesta = run(pedir("GET", ruta_resultado(context["comision"], sufijo), context["docente"]))
    assert respuesta.status_code == 200, respuesta.text
    return respuesta


def _fila(context, respuesta) -> dict:
    assert respuesta.status_code == 200, respuesta.text
    return next(f for f in respuesta.json()["filas"] if f["estudiante_id"] == context["estudiante"])


async def _sembrar_comision(context, evaluaciones: tuple[int, ...], puntos: tuple[int, int]):
    """El estudiante observado y un compañero, dos puntajes en vivo y N actividades.

    `evaluaciones` dice las correctas sobre 5 de cada actividad que el observado rindió; con una
    tupla vacía no rinde ninguna.
    """
    ids = [e for e, _ in await crear_estudiantes(str(context["comision"]), 2)]
    context["estudiante"] = ids[0]
    for numero in range(max(1, len(evaluaciones))):
        actividad_id, filas = actividad_cerrada(
            context["materia"], f"Parcial {numero + 1}", context["comision"]
        )
        await sembrar(filas, [])
        context.setdefault("actividades", []).append(actividad_id)
        if numero < len(evaluaciones):
            await sembrar(
                evaluacion_finalizada(actividad_id, ids[0], evaluaciones[numero], total=5), []
            )
    filas, ranking = sesion_finalizada(
        context["comision"], context["materia"], {ids[0]: puntos[0], ids[1]: puntos[1]}
    )
    await sembrar(filas, ranking)


# --- Given ---


@given("una comisión abierta con un docente asignado")
def comision_abierta(context):
    context["comision"], context["materia"], context["docente"] = run(comision_con_docente())


@given("la comisión tiene guardado peso 0,7")
def guardado_siete(context):
    assert _guardar(context, 0.7).status_code == 200


@given("un estudiante con 8,0 en evaluaciones y 5,0 en vivo")
def ocho_y_cinco(context):
    run(_sembrar_comision(context, (4,), (100, 200)))


@given("una comisión cerrada con peso 0,7 sin promediar las no realizadas")
def cerrada_con_siete(context):
    assert _guardar(context, 0.7, False).status_code == 200
    run(_sembrar_comision(context, (4,), (100, 200)))
    _cerrar(context)


@given("la comisión no promedia las no realizadas")
def no_promedia(context):
    assert _guardar(context, 0.5, False).status_code == 200


@given("un estudiante que hizo una de dos actividades, con 8,0")
def una_de_dos(context):
    async def preparar() -> None:
        await _sembrar_comision(context, (4,), (100, 200))
        _, filas = actividad_cerrada(context["materia"], "Parcial 2", context["comision"])
        await sembrar(filas, [])

    run(preparar())


@given("un estudiante sin evaluaciones y con 10,0 en vivo")
def sin_evaluaciones(context):
    run(_sembrar_comision(context, (), (200, 100)))


@given("la comisión se cerró")
def se_cerro(context):
    _cerrar(context)


@given("un resultado calculado con los parámetros por defecto")
def calculado_por_defecto(context):
    run(_sembrar_comision(context, (4,), (100, 200)))
    _cerrar(context)
    _resultado(context)


@given("la comisión se reabre y se guarda peso 0,7")
def reabrir_y_guardar(context):
    respuesta = run(pedir("POST", f"/comisiones/{context['comision']}/reabrir", context["docente"]))
    assert respuesta.status_code == 200, respuesta.text
    assert _guardar(context, 0.7).status_code == 200


@given("un estudiante con una evaluación en curso y ninguna finalizada")
def en_curso(context):
    async def preparar() -> None:
        await _sembrar_comision(context, (), (100, 200))
        await sembrar(evaluacion_en_curso(context["actividades"][0], context["estudiante"]), [])

    run(preparar())


@given("una comisión abierta sin estudiantes")
def sin_estudiantes(context):
    assert _consultar(context).status_code == 200


@given("un docente que no está asignado a la comisión")
def docente_ajeno(context):
    context["ajeno"] = headers_de(uuid.uuid4(), TipoPerfil.DOCENTE)


# --- When ---


@when("el docente consulta los parámetros")
def consulta(context):
    context["respuesta"] = _consultar(context)


@when("el docente guarda peso 0,7 sin promediar las no realizadas")
def guarda_sin_promediar(context):
    assert _guardar(context, 0.7, False).status_code == 200


@when(parsers.re(r"el docente guarda peso (?P<peso>-?\d+,\d+)$"))
def guarda(context, peso):
    _guardar(context, _numero(peso))


@when("se cierra la comisión y se pide el resultado final")
@when("se cierra de nuevo y se pide el resultado final")
def cerrar_y_pedir(context):
    _cerrar(context)
    context["respuesta"] = _resultado(context)


@when("el docente descarga el reporte")
def descarga(context):
    context["respuesta"] = _resultado(context, "/reporte.pdf")


@when("el docente guarda parámetros o pide la vista previa")
def guarda_o_preve(context):
    context["respuestas"] = [_guardar(context, 0.7), _prever(context)]


@when("el docente pide la vista previa con peso 0,7")
def preve_con_siete(context):
    context["respuesta"] = _prever(context, 0.7)


@when("el docente pide la vista previa")
def preve(context):
    context["respuesta"] = _prever(context)


@when("consulta, guarda o pide la vista previa")
def opera_el_ajeno(context):
    ajeno = context["ajeno"]
    guardado = run(
        pedir("PUT", ruta_parametros(context["comision"]), ajeno, cuerpo_de_parametros(0.7))
    )
    context["respuestas"] = [_consultar(context, ajeno), guardado, _prever(context, headers=ajeno)]


# --- Then ---


@then("recibe peso 0,5 y la evaluación no realizada cuenta 0")
def por_defecto(context):
    assert context["respuesta"].json() == cuerpo_de_parametros(0.5, True)


@then("al consultarlos recibe peso 0,7 sin promediar las no realizadas")
def quedaron(context):
    assert _consultar(context).json() == cuerpo_de_parametros(0.7, False)


@then(parsers.parse("su final es {final}"))
def su_final(context, final):
    assert _fila(context, context["respuesta"])["final"] == _numero(final)


@then("el resultado indica peso 0,7")
def indica_siete(context):
    assert context["respuesta"].json()["peso_evaluaciones"] == 0.7


@then("el PDF dice evaluaciones 70 %, en vivo 30 % y que la no realizada se excluye")
def pdf_con_parametros(context):
    lector = PdfReader(io.BytesIO(context["respuesta"].content))
    texto = " ".join(" ".join(p.extract_text() for p in lector.pages).split())
    assert "evaluaciones 70 % y en vivo 30 %" in texto
    assert "evaluación no realizada: se excluye" in texto


@then("su componente de evaluaciones es 8,0")
def componente_ocho(context):
    assert _fila(context, context["respuesta"])["evaluaciones"] == 8.0


@then("no tiene dato de evaluaciones y su final es 10,0")
def sin_dato(context):
    fila = _fila(context, context["respuesta"])
    assert (fila["evaluaciones"], fila["final"]) == (None, 10.0)


@then("la operación se rechaza con 422")
def rechazo_422(context):
    assert context["respuesta"].status_code == 422, context["respuesta"].text


@then("los parámetros siguen siendo los de por defecto")
def siguen_por_defecto(context):
    assert _consultar(context).json() == cuerpo_de_parametros(0.5, True)


@then("cada operación se rechaza con 409")
def todas_409(context):
    assert [r.status_code for r in context["respuestas"]] == [409, 409]


@then("consultar los parámetros sigue permitido")
def consultar_permitido(context):
    assert _consultar(context).status_code == 200


@then("hay una foto nueva con peso 0,7")
def foto_nueva(context):
    assert context["respuesta"].json()["peso_evaluaciones"] == 0.7
    assert run(cantidad_de_fotos()) == 2


@then("la anterior conserva peso 0,5")
def anterior_intacta(context):
    pesos = [Decimal(p["peso_evaluaciones"]) for p in run(parametros_de_las_fotos())]
    assert pesos == [Decimal("0.5"), Decimal("0.7")]


@then("su final en la vista previa es 7,1")
def final_previsto(context):
    assert _fila(context, context["respuesta"])["final"] == 7.1


@then("no se guardan parámetros ni foto")
def nada_guardado(context):
    assert _consultar(context).json() == cuerpo_de_parametros(0.5, True)
    assert run(cantidad_de_fotos()) == 0


@then("esa actividad cuenta como no realizada")
def cuenta_cero(context):
    assert _fila(context, context["respuesta"])["evaluaciones"] == 0.0


@then("cada operación se rechaza con 403")
def todas_403(context):
    assert [r.status_code for r in context["respuestas"]] == [403, 403, 403]
