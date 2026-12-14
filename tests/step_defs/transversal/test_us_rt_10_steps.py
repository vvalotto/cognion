"""Steps BDD de `US-RT-10`: materia dada de baja, reglas repetidas e informes (`@backend`).

Los escenarios de la materia dada de baja y de los informes corren contra la API y la base; los
de autorización corren contra los casos de uso con dobles, porque prueban la regla.
"""

from __future__ import annotations

import asyncio
from uuid import uuid4

import pytest
from pytest_bdd import given, scenarios, then, when
from sqlalchemy import text

from src.banco_preguntas.entities.banco import Banco
from src.banco_preguntas.entities.dificultad import Dificultad
from src.banco_preguntas.entities.errors import MateriaNoAutorizada as BancoNoAutorizada
from src.banco_preguntas.entities.importancia import Importancia
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.banco_preguntas.use_cases.cargar_pregunta_verdadero_falso import (
    CargarPreguntaVerdaderoFalsoUseCase,
)
from src.identidad.entities.comision import Comision
from src.identidad.entities.errors import ComisionNoAutorizada
from src.identidad.use_cases.listar_estudiantes_de_comision import (
    ListarEstudiantesDeComisionUseCase,
)
from src.identidad.use_cases.obtener_comision import ObtenerComisionUseCase
from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.transversal import test_materia_dada_de_baja as baja
from tests.step_defs.actividad_evaluativa._constancia_api import (
    evaluacion_finalizada,
    limpiar,
    pedir,
    preparar_aula,
)
from tests.step_defs.banco_preguntas._importacion_api import enviar
from tests.unit.banco_preguntas._importacion import archivo, verdadero_falso
from tests.unit.inc1._fakes import (
    FakeComisionQueryRepository,
    FakeComisionRepository,
    FakeNombreUsuarioQuery,
)
from tests.unit.inc2._fakes import (
    FakeBancoRepository,
    FakeComisionConsultaPort,
    FakePreguntaRepository,
    crear_verificador,
)

pytestmark = pytest.mark.historia("US-RT-10")

scenarios("../../features/transversal/US-RT-10-reglas-repetidas-e-informes.feature")


@pytest.fixture
def contexto() -> dict:
    """Estado compartido entre los pasos de un escenario."""
    return {}


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


async def _armar_aula(*, de_baja: bool):
    await limpiar()
    aula = await preparar_aula(preguntas=3)
    if de_baja:
        async with unidad_de_trabajo() as session:
            await session.execute(
                text("UPDATE materia SET activa = FALSE WHERE id = :id"),
                {"id": aula.materia_id},
            )
    return aula


async def _cantidad_de_preguntas(banco_id: str) -> int:
    async with unidad_de_trabajo() as session:
        fila = await session.execute(
            text("SELECT count(*) FROM pregunta_plantilla WHERE banco_id = :id"),
            {"id": banco_id},
        )
        return fila.scalar_one()


async def _con_banco():
    aula = await _armar_aula(de_baja=True)
    banco_id = await baja._banco_de(aula)
    return aula, banco_id, await _cantidad_de_preguntas(banco_id)


# --- Escenarios 1 y 2: cargar e importar ---


@given("una materia dada de baja con su banco")
def _materia_de_baja_con_banco(contexto):
    contexto["aula"], contexto["banco_id"], contexto["antes"] = run(_con_banco())


@when("un docente asignado carga una pregunta")
def _cargar(contexto):
    contexto["respuesta"] = run(
        pedir(
            "POST",
            "/preguntas/verdadero-falso",
            contexto["aula"].docente,
            json=baja._pregunta_vf(contexto["banco_id"]),
        )
    )


@when("un docente asignado importa un archivo de preguntas")
def _importar(contexto):
    contexto["respuesta"] = run(
        enviar(
            contexto["banco_id"],
            archivo(verdadero_falso("¿Se importa?")),
            contexto["aula"].docente,
        )
    )


@then("responde 422 y no se crea nada")
def _422_sin_cambios(contexto):
    assert contexto["respuesta"].status_code == 422, contexto["respuesta"].text
    assert run(_cantidad_de_preguntas(contexto["banco_id"])) == contexto["antes"]


# --- Escenario 3: comisión, actividad y sesión ---


@given("una materia dada de baja")
def _materia_de_baja(contexto):
    contexto["aula"] = run(_armar_aula(de_baja=True))


@when("se intenta crear una comisión, una actividad o una sesión en vivo")
def _crear_las_tres(contexto):
    aula = contexto["aula"]
    run(baja.test_no_se_crea_una_comision(aula))
    run(baja.test_no_se_crea_una_actividad(aula))
    run(baja.test_no_se_crea_una_sesion_en_vivo(aula))
    contexto["rechazadas"] = 3


@then("cada una responde 422")
def _cada_una_422(contexto):
    assert contexto["rechazadas"] == 3


# --- Escenario 4: la consulta sigue ---


@given("una materia dada de baja con preguntas y comisiones")
def _de_baja_con_preguntas(contexto):
    contexto["aula"] = run(_armar_aula(de_baja=True))


@when("un docente asignado consulta su banco y sus comisiones")
def _consultar(contexto):
    run(baja.test_la_comision_y_el_banco_se_siguen_consultando(contexto["aula"]))
    contexto["consultado"] = True


@then("recibe los datos")
def _recibe(contexto):
    assert contexto["consultado"]


# --- Escenario 5: docente sin identificador ---


@given("un caso de uso de preguntas que recibe a un docente sin identificador")
def _caso_sin_docente(contexto):
    bancos = FakeBancoRepository()
    banco = Banco.crear(uuid4())
    run(bancos.guardar(banco))
    contexto["banco_id"] = banco.id
    contexto["caso"] = CargarPreguntaVerdaderoFalsoUseCase(
        FakePreguntaRepository(), crear_verificador(bancos, FakeComisionConsultaPort())
    )


@when("se lo ejecuta")
def _ejecutar_sin_docente(contexto):
    metadatos = MetadatosPregunta("¿Sí?", "U1", "T1", Dificultad.BAJO, Importancia.BAJO)
    try:
        run(contexto["caso"].execute(contexto["banco_id"], metadatos, True, docente_id=None))
    except BancoNoAutorizada:
        contexto["rechazado"] = True


@then("se rechaza")
def _rechazado(contexto):
    assert contexto["rechazado"]


# --- Escenario 6: docente ajeno a la comisión ---


@given("un docente sin asignación a una comisión")
def _docente_ajeno(contexto):
    repo = FakeComisionRepository()
    comision = Comision.crear(uuid4(), "lu 10-12", uuid4())
    run(repo.guardar(comision))
    contexto["comision_id"] = comision.id
    contexto["obtener"] = ObtenerComisionUseCase(repo, FakeNombreUsuarioQuery())
    contexto["listar"] = ListarEstudiantesDeComisionUseCase(repo, FakeComisionQueryRepository())


@when("pide la comisión o sus estudiantes")
def _pedir_comision(contexto):
    contexto["rechazos"] = 0
    for caso in (contexto["obtener"], contexto["listar"]):
        try:
            run(caso.execute(contexto["comision_id"], uuid4()))
        except ComisionNoAutorizada:
            contexto["rechazos"] += 1
    contexto["admin"] = [
        run(caso.execute(contexto["comision_id"], None))
        for caso in (contexto["obtener"], contexto["listar"])
    ]


@then("responde 403 y el administrador sí los ve")
def _403_y_admin(contexto):
    assert contexto["rechazos"] == 2
    assert all(resultado is not None for resultado in contexto["admin"])


# --- Escenarios 7 y 8: los informes cuentan lo no respondido como incorrecto ---


async def _evaluacion_con_un_acierto():
    aula = await _armar_aula(de_baja=False)
    await evaluacion_finalizada(aula, [True, None, None])
    return aula


@given("un estudiante que respondió bien 1 de 3 preguntas de una actividad finalizada")
def _un_acierto_de_tres(contexto):
    contexto["aula"] = run(_evaluacion_con_un_acierto())


@given("una evaluación finalizada con preguntas sin responder")
def _con_sin_responder(contexto):
    contexto["aula"] = run(_evaluacion_con_un_acierto())


@when("el docente pide el desempeño de la comisión")
def _desempeno_de_la_comision(contexto):
    aula = contexto["aula"]
    respuesta = run(
        pedir(
            "GET",
            f"/analytics/materias/{aula.materia_id}/comisiones/{aula.comision_id}/desempeno",
            aula.docente,
        )
    )
    assert respuesta.status_code == 200, respuesta.text
    contexto["filas"] = respuesta.json()


@then("el porcentaje es 33,33 y no 100")
def _porcentaje(contexto):
    estudiante_id = contexto["aula"].estudiantes[0][0]
    fila = next(f for f in contexto["filas"] if f["estudiante_id"] == str(estudiante_id))
    assert fila["porcentaje_aciertos_acumulado"] == pytest.approx(33.33, abs=0.01)


@when("se piden el desempeño, la tasa de error por tema y el ranking de falladas")
def _los_tres_informes(contexto):
    aula = contexto["aula"]
    base = f"/analytics/materias/{aula.materia_id}"
    estudiante_id = aula.estudiantes[0][0]
    contexto["informes"] = {
        nombre: run(pedir("GET", ruta, aula.docente))
        for nombre, ruta in {
            "desempeno": f"{base}/estudiantes/{estudiante_id}/desempeno",
            "tema": f"{base}/tasa-error-por-tema",
            "ranking": f"{base}/ranking-preguntas-falladas",
        }.items()
    }


@then("las preguntas sin responder figuran como incorrectas")
def _figuran_incorrectas(contexto):
    informes = {k: r.json() for k, r in contexto["informes"].items()}
    assert all(r.status_code == 200 for r in contexto["informes"].values())
    assert informes["desempeno"]["resumen"]["total_incorrectas"] == 2
    assert sum(f["cantidad_incorrectas"] for f in informes["tema"]) == 2
    assert sum(f["cantidad_fallos"] for f in informes["ranking"]) == 2
