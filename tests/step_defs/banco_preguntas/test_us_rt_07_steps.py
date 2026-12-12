"""Steps BDD de `US-RT-07`: edición de verdadero/falso y operaciones de materias."""

from __future__ import annotations

import asyncio
import uuid

import pytest
from pytest_bdd import given, parsers, scenarios, then, when

from src.shared.entities.tipo_perfil import TipoPerfil
from tests.integration.banco_preguntas.api.test_administrar_materias_integration import (
    _con_pregunta,
    _contar,
    _crear,
    _listada,
)
from tests.integration.banco_preguntas.api.test_edicion_verdadero_falso_integration import (
    _activas,
    _edicion,
    _pedir,
    _pregunta_vf,
)
from tests.integration.conftest import _headers_con_rol

pytestmark = pytest.mark.historia("US-RT-07")

scenarios("../../features/banco_preguntas/US-RT-07-vf-y-materias.feature")


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture
def admin():
    return _headers_con_rol(TipoPerfil.ADMINISTRADOR)


@pytest.fixture
def docente():
    return _headers_con_rol(TipoPerfil.DOCENTE)


@pytest.fixture
def ctx():
    return {}


# --- A. Verdadero/falso ---


@given("una pregunta de verdadero/falso con respuesta correcta Verdadero")
def _vf_verdadero(ctx, admin, docente):
    ctx["pregunta"] = run(_pregunta_vf(admin, docente, respuesta=True))


@when("el docente la edita cambiando solo el texto y sin respuesta correcta")
def _editar_sin_respuesta(ctx, docente):
    pregunta = ctx["pregunta"]
    ctx["respuesta"] = run(
        _pedir(
            "PUT",
            f"/preguntas/{pregunta['id']}",
            docente,
            json=_edicion(pregunta, texto="El sol es una estrella grande."),
        )
    )


@when("el docente la edita cambiando el texto y mandando Verdadero")
def _editar_con_verdadero(ctx, docente):
    pregunta = ctx["pregunta"]
    ctx["respuesta"] = run(
        _pedir(
            "PUT",
            f"/preguntas/{pregunta['id']}",
            docente,
            json=_edicion(
                pregunta, texto="El sol es una estrella grande.", respuesta_correcta=True
            ),
        )
    )


@when("el docente la edita mandando Falso")
def _editar_con_falso(ctx, docente):
    pregunta = ctx["pregunta"]
    ctx["respuesta"] = run(
        _pedir(
            "PUT",
            f"/preguntas/{pregunta['id']}",
            docente,
            json=_edicion(pregunta, respuesta_correcta=False),
        )
    )


@then("responde 422 con el mensaje de la respuesta faltante y la pregunta no cambia")
def _rechazada_sin_cambios(ctx, docente):
    respuesta = ctx["respuesta"]
    assert respuesta.status_code == 422, respuesta.text
    assert "respuesta correcta" in respuesta.text
    activas = run(_activas(ctx["pregunta"], docente))
    assert [(p["id"], p["respuesta_correcta"]) for p in activas] == [(ctx["pregunta"]["id"], True)]


@then("se crea la versión nueva con Verdadero")
def _version_con_verdadero(ctx):
    respuesta = ctx["respuesta"]
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["id"] != ctx["pregunta"]["id"]
    assert respuesta.json()["respuesta_correcta"] is True


@then("se crea la versión nueva con Falso")
def _version_con_falso(ctx):
    respuesta = ctx["respuesta"]
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["respuesta_correcta"] is False


# --- B. Materias ---


@given("una materia existente")
def _materia(ctx, admin):
    ctx["materia"] = run(_crear(admin))


@given("dos materias")
def _dos_materias(ctx, admin):
    ctx["materia"] = run(_crear(admin))
    ctx["otra"] = run(_crear(admin))


@given("una materia deshabilitada")
def _materia_deshabilitada(ctx, admin, docente):
    ctx["materia"] = run(_con_pregunta(admin, docente))
    baja = run(_pedir("DELETE", f"/materias/{ctx['materia']['id']}", admin))
    assert baja.status_code == 200 and baja.json()["activa"] is False


@given("una materia sin preguntas ni comisiones")
def _materia_sin_datos(ctx, admin):
    ctx["materia"] = run(_crear(admin))


@given("una materia con preguntas o con comisiones")
def _materia_con_datos(ctx, admin, docente):
    ctx["materia"] = run(_con_pregunta(admin, docente))


@given("un docente")
def _un_docente(ctx, admin):
    ctx["materia"] = run(_crear(admin))


@when("el administrador la renombra con un nombre libre")
def _renombrar_libre(ctx, admin):
    ctx["nuevo"] = f"Renombrada {uuid.uuid4()}"
    ctx["respuesta"] = run(
        _pedir("PATCH", f"/materias/{ctx['materia']['id']}", admin, json={"nombre": ctx["nuevo"]})
    )


@when("el administrador renombra una con el nombre de la otra")
def _renombrar_repetido(ctx, admin):
    ctx["respuesta"] = run(
        _pedir(
            "PATCH",
            f"/materias/{ctx['materia']['id']}",
            admin,
            json={"nombre": ctx["otra"]["nombre"]},
        )
    )


@when("el administrador la reactiva")
def _reactivar(ctx, admin):
    ctx["respuesta"] = run(_pedir("POST", f"/materias/{ctx['materia']['id']}/activar", admin))


@when("el administrador la elimina")
def _eliminar(ctx, admin):
    ctx["respuesta"] = run(_pedir("DELETE", f"/materias/{ctx['materia']['id']}", admin))


@when("intenta renombrar, reactivar o eliminar una materia")
def _intentos_de_docente(ctx, docente):
    id_ = ctx["materia"]["id"]
    ctx["respuestas"] = [
        run(_pedir("PATCH", f"/materias/{id_}", docente, json={"nombre": "Otro"})),
        run(_pedir("POST", f"/materias/{id_}/activar", docente)),
        run(_pedir("DELETE", f"/materias/{id_}", docente)),
    ]


@then("el nombre queda guardado")
def _nombre_guardado(ctx, admin):
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text
    assert run(_listada(ctx["materia"]["id"], admin))["nombre"] == ctx["nuevo"]


@then("responde 409 y el nombre no cambia")
def _conflicto(ctx, admin):
    assert ctx["respuesta"].status_code == 409, ctx["respuesta"].text
    assert run(_listada(ctx["materia"]["id"], admin))["nombre"] == ctx["materia"]["nombre"]


@then("vuelve a aparecer en los listados")
def _vuelve_a_listarse(ctx, admin):
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text
    assert run(_listada(ctx["materia"]["id"], admin)) is not None


@then("responde 204 y la materia y su banco ya no existen")
def _borrada(ctx):
    assert ctx["respuesta"].status_code == 204, ctx["respuesta"].text
    assert run(_contar("materia", "id", ctx["materia"]["id"])) == 0
    assert run(_contar("banco", "materia_id", ctx["materia"]["id"])) == 0


@then("queda deshabilitada y sus datos siguen ahí")
def _deshabilitada(ctx):
    assert ctx["respuesta"].status_code == 200, ctx["respuesta"].text
    assert ctx["respuesta"].json()["activa"] is False
    assert run(_contar("materia", "id", ctx["materia"]["id"])) == 1
    assert run(_contar("pregunta_plantilla", "banco_id", ctx["materia"]["banco_id"])) == 1


@then("responde 403")
def _prohibido(ctx):
    assert [r.status_code for r in ctx["respuestas"]] == [403, 403, 403]
