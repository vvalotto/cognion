"""Steps BDD de `US-13.3.4`: retiro de las invitaciones, contra la API y la base."""

from __future__ import annotations

import asyncio
import uuid
from collections.abc import Iterator
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from sqlalchemy import text

from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.identidad.api._apoyo_de_alta_y_baja import (
    CLAVE,
    admin_suelto,
    contar,
    crear_aula,
    limpiar_todo,
    pedir,
)
from tests.integration.inc6._helpers import headers_de
from tests.unit.inc9._base_descartable import BaseDescartable

pytestmark = pytest.mark.historia("US-13.3.4")

scenarios("../../features/identidad/US-13.3.4-retiro-de-invitaciones.feature")

ANTERIOR = "d5e7a9c1b3f6"
RETIRO = "e6f8a0b2c4d7"


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture(autouse=True)
def base_limpia():
    """Cada escenario arma lo suyo."""
    run(limpiar_todo())
    yield
    run(limpiar_todo())


@pytest.fixture
def ctx() -> Iterator[dict[str, Any]]:
    """Estado del escenario; borra la base de migraciones si el escenario creó una."""
    estado: dict[str, Any] = {}
    yield estado
    if "base" in estado:
        estado["base"].borrar()


# --- Rutas retiradas ---


@given("una comisión abierta con su docente")
def comision_con_docente(ctx):
    ctx["aula"] = run(crear_aula())


@when(parsers.parse("el docente pide {metodo} {ruta}"))
def pide_la_ruta(ctx, metodo, ruta):
    ruta = ruta.format(comision=ctx["aula"].comision_id, token="a" * 43)
    ctx["respuesta"] = run(pedir(metodo, ruta, ctx["aula"].docente, json={}))


@then("la aplicación responde que esa ruta no existe")
def ruta_inexistente(ctx):
    assert ctx["respuesta"].status_code in (404, 405), ctx["respuesta"].text


# --- La tabla ---


@given("la base con todas las migraciones aplicadas")
def base_migrada():
    """La base de la corrida ya está en la última revisión."""


@then("no hay una tabla de invitaciones")
def sin_tabla():
    async def existe() -> bool:
        async with unidad_de_trabajo() as session:
            return (
                await session.execute(text("SELECT to_regclass('public.invitacion')"))
            ).scalar_one() is not None

    assert run(existe()) is False


# --- Estudiante sin link ---


@when('un estudiante crea su cuenta y se anota en la comisión desde "Mis materias"')
def estudiante_se_anota(ctx):
    cuerpo = {"nombre": "Est", "email": f"e.{uuid.uuid4()}@fiuner.edu.ar", "password": CLAVE}
    creado = run(pedir("POST", "/identidad/autoregistro/estudiante", json=cuerpo))
    assert creado.status_code == 201, creado.text
    ctx["estudiante"] = headers_de(uuid.UUID(creado.json()["id"]), TipoPerfil.ESTUDIANTE)
    anotado = run(
        pedir(
            "POST",
            "/identidad/estudiante/inscripciones",
            ctx["estudiante"],
            json={"comision_id": ctx["aula"].comision_id},
        )
    )
    assert anotado.status_code == 201, anotado.text


@then("la ve entre las que cursa")
def la_ve_cursando(ctx):
    listado = run(pedir("GET", "/identidad/estudiante/comisiones", ctx["estudiante"])).json()
    assert [c["id"] for c in listado["cursando"]] == [ctx["aula"].comision_id]


@then("ve las actividades de la comisión")
def ve_las_actividades(ctx):
    respuesta = run(
        pedir(
            "GET",
            f"/actividades/mis-actividades?materia_id={ctx['aula'].materia_id}",
            ctx["estudiante"],
        )
    )
    assert respuesta.status_code == 200, respuesta.text


# --- La migración, con datos ---


def _migrar(ctx: dict[str, Any], destino: str) -> None:
    resultado = ctx["base"].alembic("upgrade", destino)
    assert resultado.returncode == 0, resultado.stderr[-800:]


@given("un estudiante inscripto en una comisión")
def estudiante_inscripto_con_invitaciones(ctx):
    base = ctx["base"] = BaseDescartable()
    base.crear()
    _migrar(ctx, ANTERIOR)
    admin, docente, estudiante, comision = (uuid.uuid4() for _ in range(4))
    cuenta = (
        "INSERT INTO usuario (id, nombre, email, password_hash, bloqueada,"
        " intentos_fallidos_login, intentos_fallidos_password, creado_en, deshabilitada)"
        " VALUES ('{0}', 'X', '{0}@x.com', 'h', false, 0, 0, now(), false);"
    )
    sql = "".join(cuenta.format(i) for i in (admin, docente, estudiante))
    sql += f"INSERT INTO administrador (id) VALUES ('{admin}');"
    sql += f"INSERT INTO docente (id) VALUES ('{docente}');"
    sql += f"INSERT INTO estudiante (id) VALUES ('{estudiante}');"
    sql += (
        "INSERT INTO comision (id, materia_id, horario, administrador_id, activa, cerrada)"
        f" VALUES ('{comision}', '{uuid.uuid4()}', 'lu', '{admin}', true, false);"
    )
    sql += (
        "INSERT INTO inscripcion (estudiante_id, comision_id, estado, inscripta_en)"
        f" VALUES ('{estudiante}', '{comision}', 'activa', now());"
    )
    sql += (
        "INSERT INTO invitacion (id, comision_id, docente_id, token, generada_en, expira_en)"
        f" VALUES ('{uuid.uuid4()}', '{comision}', '{docente}', 'tok', now(), now());"
    )
    base.consulta(sql)
    assert base.consulta("SELECT count(*) FROM invitacion") == "1"
    ctx.update(estudiante=str(estudiante), comision=str(comision))


@when("se retiran las invitaciones")
def se_retiran(ctx):
    _migrar(ctx, RETIRO)


@then("el estudiante sigue cursando esa comisión")
def sigue_cursando(ctx):
    base = ctx["base"]
    assert base.consulta("SELECT to_regclass('public.invitacion')") == ""
    filas = base.consulta(
        "SELECT estudiante_id || ' ' || comision_id || ' ' || estado FROM inscripcion"
    )
    assert filas == f"{ctx['estudiante']} {ctx['comision']} activa"


# --- Eliminar una comisión ---


@given("una comisión sin inscriptos, actividades ni sesiones")
def comision_sin_nada(ctx):
    ctx["aula"] = run(crear_aula())


@when("el administrador la elimina")
def elimina(ctx):
    ctx["respuesta"] = run(
        pedir("DELETE", f"/comisiones/{ctx['aula'].comision_id}", admin_suelto())
    )


@then("la comisión se borra")
def se_borra(ctx):
    assert ctx["respuesta"].status_code == 204, ctx["respuesta"].text
    assert run(contar("comision", "id = CAST(:id AS uuid)", id=ctx["aula"].comision_id)) == 0
