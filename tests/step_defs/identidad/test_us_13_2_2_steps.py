"""Steps BDD de `US-13.2.2`: comisiones abiertas y anotarse, contra la API."""

from __future__ import annotations

import asyncio
import uuid
from typing import Any

import pytest
from pytest_bdd import given, parsers, scenarios, then, when
from sqlalchemy import text

from src.identidad.entities.comision import Comision
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.repositories.comision_repository import SQLAlchemyComisionRepository
from src.identidad.frameworks.repositories.usuario_repository import SQLAlchemyUsuarioRepository
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.identidad.api._apoyo_de_alta_y_baja import (
    CLAVE,
    admin_suelto,
    contar,
    limpiar_todo,
    pedir,
)
from tests.integration.inc6._helpers import headers_de
from tests.step_defs.actividad_evaluativa._eliminacion_api import crear_actividad, preparar_aula

pytestmark = pytest.mark.historia("US-13.2.2")

scenarios("../../features/identidad/US-13.2.2-mis-materias.feature")

COMISIONES = "/identidad/estudiante/comisiones"
INSCRIPCIONES = "/identidad/estudiante/inscripciones"


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture(autouse=True)
def base_limpia():
    run(limpiar_todo())
    yield
    run(limpiar_todo())


@pytest.fixture
def ctx() -> dict[str, Any]:
    return {}


async def _materia(nombre: str) -> str:
    creada = await pedir("POST", "/materias", admin_suelto(), json={"nombre": nombre})
    assert creada.status_code == 201, creada.text
    return creada.json()["id"]


async def _comision(
    materia_id: str, horario: str = "lu 10-12", docente: str | None = "Docente"
) -> str:
    """Una comisión abierta de la materia, con un docente de ese nombre o sin ninguno."""
    async with unidad_de_trabajo() as session:
        usuarios = SQLAlchemyUsuarioRepository(session)
        admin = Usuario.crear(
            "Admin", f"a.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        await usuarios.guardar(admin)
        comisiones = SQLAlchemyComisionRepository(session)
        comision = Comision.crear(uuid.UUID(materia_id), horario, admin.id)
        await comisiones.guardar(comision)
        if docente is not None:
            persona = Usuario.crear(
                docente, f"d.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE
            )
            await usuarios.guardar(persona)
            comision.asignar_docente(persona.id)
            await comisiones.actualizar(comision)
    return str(comision.id)


async def _sql(sentencia: str, **params: Any) -> None:
    async with unidad_de_trabajo() as session:
        await session.execute(text(sentencia), params)


def _cerrar(comision: str) -> None:
    run(_sql("UPDATE comision SET cerrada = true WHERE id = CAST(:id AS uuid)", id=comision))


def _nueva(horario: str = "lu 10-12", materia: str | None = None, **kw: Any) -> str:
    materia = materia or run(_materia(f"M {uuid.uuid4()}"))
    return run(_comision(materia, horario, **kw))


def _materia_de(comision: str) -> str:
    async def leer() -> str:
        async with unidad_de_trabajo() as session:
            fila = await session.execute(
                text("SELECT materia_id FROM comision WHERE id = CAST(:id AS uuid)"),
                {"id": comision},
            )
            return str(fila.scalar_one())

    return run(leer())


def _estudiante() -> tuple[str, dict[str, str]]:
    cuerpo = {"nombre": "Est", "email": f"e.{uuid.uuid4()}@fiuner.edu.ar", "password": CLAVE}
    creado = run(pedir("POST", "/identidad/autoregistro/estudiante", json=cuerpo))
    assert creado.status_code == 201, creado.text
    id_ = creado.json()["id"]
    return id_, headers_de(uuid.UUID(id_), TipoPerfil.ESTUDIANTE)


def _nuevo_estudiante(ctx) -> None:
    ctx["id"], ctx["headers"] = _estudiante()


def _anotar(ctx, comision: str, **extra: Any):
    ctx["respuesta"] = run(
        pedir("POST", INSCRIPCIONES, ctx["headers"], json={"comision_id": comision, **extra})
    )
    return ctx["respuesta"]


def _anotado(ctx, comision: str) -> None:
    assert _anotar(ctx, comision).status_code == 201, ctx["respuesta"].text


def _consultar(ctx) -> dict:
    respuesta = run(pedir("GET", COMISIONES, ctx["headers"]))
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


def _inscripciones(estudiante: str, donde: str = "TRUE") -> int:
    return run(
        contar("inscripcion", f"estudiante_id = CAST(:id AS uuid) AND {donde}", id=estudiante)
    )


def _ids(listado: list[dict]) -> list[str]:
    return [c["id"] for c in listado]


# --- A. Qué ve el estudiante ---


@given("un estudiante sin inscripciones")
def sin_inscripciones(ctx):
    _nuevo_estudiante(ctx)


@given(parsers.parse('una comisión abierta de "{materia}" los lunes, con la docente "{docente}"'))
def comision_con_datos(ctx, materia, docente):
    ctx["materia"] = run(_materia(materia))
    ctx["comision"] = _nueva("lunes", ctx["materia"], docente=docente)


@when("consulta sus comisiones")
def consulta(ctx):
    ctx["listado"] = _consultar(ctx)


@then("esa comisión aparece entre las abiertas, con su materia, su horario y su docente")
def aparece_con_datos(ctx):
    assert ctx["listado"]["abiertas"] == [
        {
            "id": ctx["comision"],
            "materia_id": ctx["materia"],
            "materia": "Ingeniería de Software",
            "horario": "lunes",
            "docentes": ["Ana Ruiz"],
            "ya_cursa_la_materia": False,
        }
    ]


@then("no aparece ninguna entre las que cursa")
def no_cursa_ninguna(ctx):
    assert ctx["listado"]["cursando"] == []


@given(parsers.re(r"una comisión (?P<situacion>cerrada|dada de baja|de una .*|sin ningún .*)"))
def comision_en_situacion(ctx, situacion):
    situacion = situacion.strip()
    if situacion == "sin ningún docente asignado":
        ctx["comision"] = _nueva(docente=None)
        return
    ctx["comision"] = _nueva()
    if situacion == "cerrada":
        _cerrar(ctx["comision"])
    elif situacion == "dada de baja":
        run(
            _sql(
                "UPDATE comision SET activa = false WHERE id = CAST(:id AS uuid)",
                id=ctx["comision"],
            )
        )
    else:
        assert situacion == "de una materia dada de baja"
        run(
            _sql(
                "UPDATE materia SET activa = false WHERE id = CAST(:id AS uuid)",
                id=_materia_de(ctx["comision"]),
            )
        )


@then("esa comisión no aparece entre las abiertas")
def no_aparece(ctx):
    assert ctx["comision"] not in _ids(ctx["listado"]["abiertas"])


@given("un estudiante anotado en una comisión abierta")
def anotado_en_una(ctx):
    _nuevo_estudiante(ctx)
    ctx["comision"] = _nueva()
    _anotado(ctx, ctx["comision"])


@then("esa comisión aparece entre las que cursa")
def aparece_cursando(ctx):
    assert _ids(ctx["listado"]["cursando"]) == [ctx["comision"]]


@then("no aparece entre las abiertas")
def no_se_vuelve_a_ofrecer(ctx):
    assert ctx["comision"] not in _ids(ctx["listado"]["abiertas"])


@given("un estudiante anotado en la comisión de los lunes de una materia")
def anotado_los_lunes(ctx):
    _nuevo_estudiante(ctx)
    ctx["materia"] = run(_materia(f"M {uuid.uuid4()}"))
    ctx["lunes"] = _nueva("lunes", ctx["materia"])
    ctx["martes"] = _nueva("martes", ctx["materia"])
    _anotado(ctx, ctx["lunes"])


@given("otra comisión abierta de esa materia, los martes")
def otra_los_martes(ctx):
    assert ctx["martes"]


@given("una comisión abierta de otra materia")
def de_otra_materia(ctx):
    ctx["otra"] = _nueva()


@then("la comisión de los martes figura como de una materia que ya cursa")
def martes_marcada(ctx):
    marcas = {c["id"]: c["ya_cursa_la_materia"] for c in ctx["listado"]["abiertas"]}
    assert marcas[ctx["martes"]] is True


@then("la de la otra materia no")
def otra_sin_marca(ctx):
    marcas = {c["id"]: c["ya_cursa_la_materia"] for c in ctx["listado"]["abiertas"]}
    assert marcas[ctx["otra"]] is False


@given("comisiones abiertas de dos materias, cargadas en desorden")
def en_desorden(ctx):
    proyectos = run(_materia("Proyectos"))
    algoritmos = run(_materia("Algoritmos"))
    _nueva("martes", proyectos)
    _nueva("miércoles", algoritmos)
    _nueva("lunes", algoritmos)


@when("un estudiante consulta sus comisiones")
def un_estudiante_consulta(ctx):
    _nuevo_estudiante(ctx)
    ctx["listado"] = _consultar(ctx)


@then("las recibe ordenadas por nombre de materia y después por horario")
def ordenadas(ctx):
    assert [(c["materia"], c["horario"]) for c in ctx["listado"]["abiertas"]] == [
        ("Algoritmos", "lunes"),
        ("Algoritmos", "miércoles"),
        ("Proyectos", "martes"),
    ]


# --- B. Anotarse ---


@given("una comisión ofrecida, con una actividad abierta")
def ofrecida_con_actividad(ctx):
    aula = run(preparar_aula())
    ctx["materia"], ctx["comision"] = aula.materia_id, aula.comision_id
    ctx["actividad"] = run(crear_actividad(aula))


@when("se anota en esa comisión")
def se_anota(ctx):
    _anotar(ctx, ctx["comision"])


@then("queda inscripto en ella")
def queda_inscripto(ctx):
    assert ctx["respuesta"].status_code == 201, ctx["respuesta"].text
    assert ctx["respuesta"].json() == {"comision_id": ctx["comision"]}
    assert _inscripciones(ctx["id"], "estado = 'activa'") >= 1


@then("la ve entre las que cursa")
def la_ve_cursando(ctx):
    assert ctx["comision"] in _ids(_consultar(ctx)["cursando"])


@then("ve esa actividad entre las que puede rendir")
def ve_la_actividad(ctx):
    respuesta = run(
        pedir(
            "GET",
            "/actividades/mis-actividades",
            ctx["headers"],
            params={"materia_id": ctx["materia"]},
        )
    )
    assert respuesta.status_code == 200, respuesta.text
    assert ctx["actividad"] in respuesta.text


@given("un estudiante que cursa una materia")
def cursa_una(ctx):
    _nuevo_estudiante(ctx)
    ctx["primera"] = _nueva()
    _anotado(ctx, ctx["primera"])


@when("se anota en una comisión abierta de otra materia")
def se_anota_en_otra(ctx):
    ctx["segunda"] = _nueva()
    _anotar(ctx, ctx["segunda"])


@then("cursa las dos materias")
def cursa_dos(ctx):
    cursando = _consultar(ctx)["cursando"]
    assert set(_ids(cursando)) == {ctx["primera"], ctx["segunda"]}
    assert len({c["materia_id"] for c in cursando}) == 2


@when("intenta anotarse en la comisión de los martes de esa materia")
def intenta_los_martes(ctx):
    _anotar(ctx, ctx["martes"])


@then("se rechaza porque ya cursa la materia")
def rechazo_ya_cursa(ctx):
    assert ctx["respuesta"].status_code == 409, ctx["respuesta"].text
    assert "ya cursa" in ctx["respuesta"].text


@then("sigue anotado solo en la de los lunes")
def solo_lunes(ctx):
    assert _ids(_consultar(ctx)["cursando"]) == [ctx["lunes"]]


@when("intenta anotarse otra vez en esa comisión")
def otra_vez(ctx):
    _anotar(ctx, ctx["comision"])


@then("sigue teniendo una sola inscripción")
def una_sola(ctx):
    assert _inscripciones(ctx["id"]) == 1


@given("un estudiante cuya comisión de una materia se cerró")
def cursada_cerrada(ctx):
    _nuevo_estudiante(ctx)
    ctx["materia"] = run(_materia(f"M {uuid.uuid4()}"))
    ctx["anterior"] = _nueva("lunes", ctx["materia"])
    _anotado(ctx, ctx["anterior"])
    _cerrar(ctx["anterior"])


@given("otra comisión abierta de esa materia")
def otra_abierta(ctx):
    ctx["comision"] = _nueva("martes", ctx["materia"])


@when("se anota en la comisión abierta")
def recursa(ctx):
    _anotar(ctx, ctx["comision"])


@then("conserva su inscripción en la cerrada")
def conserva(ctx):
    assert _inscripciones(ctx["id"]) == 2


@given("un estudiante que dejó una comisión que sigue abierta")
def dejo(ctx):
    _nuevo_estudiante(ctx)
    ctx["comision"] = _nueva()
    _anotado(ctx, ctx["comision"])
    run(
        _sql(
            "UPDATE inscripcion SET estado = 'de_baja', baja_en = now(), "
            "baja_por = estudiante_id WHERE estudiante_id = CAST(:id AS uuid)",
            id=ctx["id"],
        )
    )


@when("se vuelve a anotar en ella")
def vuelve(ctx):
    _anotar(ctx, ctx["comision"])


@then("se reactiva su inscripción, sin crear otra")
def reactivada(ctx):
    assert ctx["respuesta"].status_code == 201, ctx["respuesta"].text
    assert _inscripciones(ctx["id"]) == 1
    assert _inscripciones(ctx["id"], "estado = 'activa' AND baja_en IS NULL") == 1


@given("dos comisiones abiertas de la misma materia")
def dos_de_la_misma(ctx):
    materia = run(_materia(f"M {uuid.uuid4()}"))
    ctx["dos"] = [_nueva("lunes", materia), _nueva("martes", materia)]


@when("pide anotarse en las dos al mismo tiempo")
def a_la_vez(ctx):
    async def juntos():
        return await asyncio.gather(
            *(
                pedir("POST", INSCRIPCIONES, ctx["headers"], json={"comision_id": c})
                for c in ctx["dos"]
            )
        )

    ctx["respuestas"] = run(juntos())


@then("uno de los pedidos se acepta y el otro se rechaza")
def uno_y_uno(ctx):
    assert sorted(r.status_code for r in ctx["respuestas"]) == [201, 409]


@then("queda con una sola inscripción activa")
def una_activa(ctx):
    assert _inscripciones(ctx["id"], "estado = 'activa'") == 1


@when("intenta anotarse en ella llamando a la API")
def intenta_por_api(ctx):
    _anotar(ctx, ctx["comision"])


@then("se rechaza como regla incumplida")
def regla_incumplida(ctx):
    assert ctx["respuesta"].status_code == 422, ctx["respuesta"].text


@then("no se crea ninguna inscripción")
def ninguna(ctx):
    assert _inscripciones(ctx["id"]) == 0


@when("intenta anotarse en una comisión que no existe")
def inexistente(ctx):
    _anotar(ctx, str(uuid.uuid4()))


@then("recibe que la comisión no existe")
def no_existe(ctx):
    assert ctx["respuesta"].status_code == 404


@given("dos estudiantes sin inscripciones y una comisión ofrecida")
def dos_estudiantes(ctx):
    _nuevo_estudiante(ctx)
    ctx["otro"], _ = _estudiante()
    ctx["comision"] = _nueva()


@when("el primero se anota mandando en el pedido el identificador del segundo")
def con_id_ajeno(ctx):
    _anotar(ctx, ctx["comision"], estudiante_id=ctx["otro"])


@then("queda inscripto el primero")
def inscripto_el_primero(ctx):
    assert ctx["respuesta"].status_code == 201, ctx["respuesta"].text
    assert _inscripciones(ctx["id"]) == 1


@then("el segundo sigue sin inscripciones")
def segundo_sin(ctx):
    assert _inscripciones(ctx["otro"]) == 0


# --- Permisos ---


@given(parsers.re(r"(?P<quien>un docente|un administrador|alguien sin sesión)"))
def quien_pide(ctx, quien):
    roles = {"un docente": TipoPerfil.DOCENTE, "un administrador": TipoPerfil.ADMINISTRADOR}
    ctx["headers"] = headers_de(uuid.uuid4(), roles[quien]) if quien in roles else {}


@when("intenta consultar sus comisiones")
def intenta_consultar(ctx):
    ctx["respuesta"] = run(pedir("GET", COMISIONES, ctx["headers"]))


@when("intenta anotarse en una comisión")
def intenta_anotarse(ctx):
    _anotar(ctx, str(uuid.uuid4()))


@then(parsers.parse("recibe {codigo:d}"))
def recibe(ctx, codigo):
    assert ctx["respuesta"].status_code == codigo, ctx["respuesta"].text
