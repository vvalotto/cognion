"""Steps BDD de `US-MF-04b`: resultado final de una comisión cerrada (escenarios `@backend`).

Los tres escenarios `@frontend` los cubren `ResultadoFinalComision.test.tsx` y
`ComisionDetalleDocente.test.tsx`.
"""

from __future__ import annotations

import asyncio
import io
import re
import uuid

import pytest
from pypdf import PdfReader
from pytest_bdd import given, parsers, scenario, then, when

from src.shared.entities.tipo_perfil import TipoPerfil
from tests.integration.analytics._resultado_final import (
    actividad_cerrada,
    cantidad_de_fotos,
    cerrar_comision,
    comision_con_docente,
    evaluacion_finalizada,
    pedir,
    ruta_resultado,
    sembrar,
    sesion_finalizada,
    vaciar,
)
from tests.integration.inc6._helpers import crear_estudiantes, headers_de
from tests.step_defs.actividad_evaluativa._eliminacion_api import limpiar

pytestmark = pytest.mark.historia("US-MF-04b")

FEATURE = "../../features/analytics/US-MF-04b-resultado-final-de-comision.feature"

ESCENARIOS_DE_BACKEND = [
    "Resultado final con ambos componentes",
    "Una evaluación no realizada cuenta 0",
    "Una pregunta sin respuesta cuenta como incorrecta",
    "En vivo relativo al máximo",
    "Los puntos de varias sesiones se acumulan",
    "Nadie sumó puntos en vivo",
    "Sin sesiones en vivo",
    "Sin actividades de período abierto",
    "Sin ningún componente",
    "Redondeo una sola vez",
    "La foto no cambia",
    "Reabrir y cerrar de nuevo",
    "Dos pedidos simultáneos",
    "Comisión abierta",
    "Docente no asignado",
    "Comisión sin estudiantes",
    "Descargar el PDF",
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


async def _estudiantes(context, cantidad: int) -> list[str]:
    creados = await crear_estudiantes(str(context["comision"]), cantidad)
    context["estudiantes"] = [estudiante for estudiante, _ in creados]
    return context["estudiantes"]


async def _actividad(context, titulo: str = "Parcial") -> uuid.UUID:
    actividad_id, filas = actividad_cerrada(context["materia"], titulo, context["comision"])
    await sembrar(filas, [])
    return actividad_id


async def _sesion(context, puntos: dict[str, int]) -> None:
    filas, ranking = sesion_finalizada(context["comision"], context["materia"], puntos)
    await sembrar(filas, ranking)


async def _rendir(
    actividad_id: uuid.UUID, estudiante: str, correctas: int, **opciones: int
) -> None:
    await sembrar(evaluacion_finalizada(actividad_id, estudiante, correctas, **opciones), [])


async def _historia_completa(context) -> None:
    """Evaluaciones 7,5 / 2,5 / 0 y en vivo 5 / 10 / 0."""
    ids = await _estudiantes(context, 3)
    primera = await _actividad(context, "Parcial 1")
    segunda = await _actividad(context, "Parcial 2")
    await _rendir(primera, ids[0], 4)
    await _rendir(segunda, ids[0], 2)
    await _rendir(primera, ids[1], 2)
    await _sesion(context, {ids[0]: 450, ids[1]: 900})
    context["segunda"] = segunda


def _pedir_resultado(context, headers: dict[str, str] | None = None, sufijo: str = ""):
    return run(
        pedir("GET", ruta_resultado(context["comision"], sufijo), headers or context["docente"])
    )


def _filas(context) -> list[dict]:
    """Las filas del resultado en el orden en que se crearon los estudiantes."""
    respuesta = context["respuesta"]
    assert respuesta.status_code == 200, respuesta.text
    por_id = {fila["estudiante_id"]: fila for fila in respuesta.json()["filas"]}
    return [por_id[estudiante] for estudiante in context["estudiantes"]]


def _columna(context, nombre: str) -> list[float | None]:
    return [fila[nombre] for fila in _filas(context)]


def _reabrir(context) -> None:
    respuesta = run(pedir("POST", f"/comisiones/{context['comision']}/reabrir", context["docente"]))
    assert respuesta.status_code == 200, respuesta.text


# --- Given ---


@given("una comisión cerrada con un docente asignado")
def comision_cerrada(context):
    context["comision"], context["materia"], context["docente"] = run(comision_con_docente())
    run(cerrar_comision(context["comision"], context["docente"]))


@given("tres estudiantes con evaluaciones finalizadas y una sesión en vivo")
def tres_estudiantes(context):
    run(_historia_completa(context))


@given("un estudiante que hizo una de dos actividades de período abierto con todas correctas")
def una_de_dos(context):
    async def preparar() -> None:
        ids = await _estudiantes(context, 1)
        primera = await _actividad(context, "Parcial 1")
        await _actividad(context, "Parcial 2")
        await _rendir(primera, ids[0], 4)

    run(preparar())


@given(
    "un estudiante con una evaluación finalizada de cuatro preguntas, una correcta y una sin "
    "responder"
)
def con_sin_responder(context):
    async def preparar() -> None:
        ids = await _estudiantes(context, 1)
        await _rendir(await _actividad(context), ids[0], 1, sin_responder=1)

    run(preparar())


@given("tres estudiantes con 300, 150 y 0 puntos acumulados en vivo")
def puntos_en_vivo(context):
    async def preparar() -> None:
        ids = await _estudiantes(context, 3)
        await _sesion(context, {ids[0]: 300, ids[1]: 150, ids[2]: 0})

    run(preparar())


@given(
    "un estudiante con 100 puntos en una sesión y 100 en otra, y otro con 200 en la primera y "
    "ninguno en la segunda"
)
def dos_sesiones(context):
    async def preparar() -> None:
        ids = await _estudiantes(context, 2)
        await _sesion(context, {ids[0]: 100, ids[1]: 200})
        await _sesion(context, {ids[0]: 100})

    run(preparar())


@given("una sesión en vivo en la que ningún estudiante sumó puntos")
def sesion_sin_puntos(context):
    async def preparar() -> None:
        ids = await _estudiantes(context, 2)
        await _sesion(context, {ids[0]: 0, ids[1]: 0})

    run(preparar())


@given("una comisión que no tuvo sesiones en vivo")
def sin_sesiones(context):
    async def preparar() -> None:
        ids = await _estudiantes(context, 1)
        await _rendir(await _actividad(context), ids[0], 3)

    run(preparar())


@given("una comisión con solo sesiones en vivo")
def solo_en_vivo(context):
    async def preparar() -> None:
        ids = await _estudiantes(context, 2)
        await _sesion(context, {ids[0]: 400, ids[1]: 100})

    run(preparar())


@given("una comisión sin actividades ni sesiones")
def sin_nada(context):
    run(_estudiantes(context, 2))


@given("un estudiante con componentes de 7,25 y 8,0 sin redondear")
def para_redondear(context):
    async def preparar() -> None:
        ids = await _estudiantes(context, 2)
        await _rendir(await _actividad(context), ids[0], 29, total=40)
        await _sesion(context, {ids[0]: 80, ids[1]: 100})

    run(preparar())


@given("un resultado ya calculado")
@given("un resultado calculado")
def resultado_calculado(context):
    run(_historia_completa(context))
    context["respuesta"] = _pedir_resultado(context)
    context["anterior"] = context["respuesta"].json()


@given("la comisión se reabre, suma datos nuevos y se cierra otra vez")
def reabrir_y_cerrar(context):
    _reabrir(context)
    run(_rendir(context["segunda"], context["estudiantes"][1], 4))
    run(cerrar_comision(context["comision"], context["docente"]))


@given("una comisión cerrada sin foto")
def cerrada_sin_foto(context):
    run(_historia_completa(context))
    assert run(cantidad_de_fotos()) == 0


@given("una comisión que no está cerrada")
def comision_abierta(context):
    _reabrir(context)


@given("un docente que no está asignado a la comisión")
def docente_ajeno(context):
    context["ajeno"] = headers_de(uuid.uuid4(), TipoPerfil.DOCENTE)


@given("una comisión cerrada sin estudiantes")
def sin_estudiantes(context):
    context["estudiantes"] = []


# --- When ---


@when("el docente pide el resultado final")
@when("el docente lo pide de nuevo")
def pide_resultado(context):
    context["respuesta"] = _pedir_resultado(context)


@when("llegan dos pedidos a la vez")
def dos_pedidos(context):
    async def a_la_vez():
        ruta = ruta_resultado(context["comision"])
        return await asyncio.gather(*(pedir("GET", ruta, context["docente"]) for _ in range(2)))

    context["respuestas"] = run(a_la_vez())


@when("pide el resultado o el PDF")
def pide_el_ajeno(context):
    context["respuestas"] = [
        _pedir_resultado(context, context["ajeno"], sufijo) for sufijo in ("", "/reporte.pdf")
    ]


@when("el docente descarga el reporte")
def descarga(context):
    context["respuesta"] = _pedir_resultado(context, sufijo="/reporte.pdf")


# --- Then ---


@then("cada estudiante tiene evaluaciones, en vivo y final con una decimal")
def tres_columnas(context):
    assert _columna(context, "evaluaciones") == [7.5, 2.5, 0.0]
    assert _columna(context, "en_vivo") == [5.0, 10.0, 0.0]


@then("el final es el promedio simple de los dos componentes")
def promedio(context):
    assert _columna(context, "final") == [6.3, 6.3, 0.0]


@then(parsers.parse("su componente de evaluaciones es {valor}"))
def componente_de_evaluaciones(context, valor):
    assert _columna(context, "evaluaciones") == [float(valor.replace(",", "."))]


@then("reciben 10,0, 5,0 y 0,0 en el componente en vivo")
def relativo(context):
    assert _columna(context, "en_vivo") == [10.0, 5.0, 0.0]


@then("ambos reciben 10,0 en el componente en vivo")
def ambos_diez(context):
    assert _columna(context, "en_vivo") == [10.0, 10.0]


@then("todos reciben 0,0 en el componente en vivo")
def todos_cero(context):
    assert _columna(context, "en_vivo") == [0.0, 0.0]


@then("el final es el de las evaluaciones")
def final_de_evaluaciones(context):
    assert _columna(context, "final") == _columna(context, "evaluaciones") == [7.5]


@then("el componente en vivo no tiene dato")
def sin_en_vivo(context):
    assert _columna(context, "en_vivo") == [None]


@then("el final es el del componente en vivo")
def final_en_vivo(context):
    assert _columna(context, "final") == _columna(context, "en_vivo") == [10.0, 2.5]


@then("el componente de evaluaciones no tiene dato")
def sin_evaluaciones(context):
    assert _columna(context, "evaluaciones") == [None, None]


@then("el final de cada estudiante no tiene dato")
def sin_final(context):
    assert _columna(context, "final") == [None, None]


@then("el final es 7,6")
def final_redondeado(context):
    assert _filas(context)[0]["final"] == 7.6


@then("recibe la misma foto con la misma fecha de cálculo")
def misma_foto(context):
    assert context["respuesta"].json() == context["anterior"]


@then("se calcula una foto nueva")
def foto_nueva(context):
    assert context["respuesta"].json()["calculado_en"] != context["anterior"]["calculado_en"]
    assert _columna(context, "evaluaciones") == [7.5, 7.5, 0.0]


@then("la foto anterior se conserva")
def conserva(context):
    assert run(cantidad_de_fotos()) == 2


@then("queda una sola foto")
def una_foto(context):
    assert [r.status_code for r in context["respuestas"]] == [200, 200]
    assert run(cantidad_de_fotos()) == 1


@then(parsers.parse("se rechaza con {codigo:d}"))
def rechazado(context, codigo):
    respuestas = context.get("respuestas") or [context["respuesta"]]
    assert [r.status_code for r in respuestas] == [codigo] * len(respuestas)


@then("recibe un PDF con la cabecera, el método de cálculo y la tabla de estudiantes")
def pdf_completo(context):
    respuesta = context["respuesta"]
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.headers["content-type"] == "application/pdf"
    lector = PdfReader(io.BytesIO(respuesta.content))
    context["texto"] = "\n".join(pagina.extract_text() for pagina in lector.pages)
    for esperado in ("lu 10-12", "ponderada-v1", "Estudiante 0", "6,3"):
        assert esperado in context["texto"]


@then("el PDF lista las actividades y sesiones consideradas")
def pdf_con_actividades(context):
    assert "Parcial 1" in context["texto"]
    assert "Parcial 2" in context["texto"]
    assert re.search(r"[Ss]esi[oó]n", context["texto"])
