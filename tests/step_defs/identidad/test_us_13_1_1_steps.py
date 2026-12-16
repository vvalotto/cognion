"""Steps BDD de `US-13.1.1`: la inscripción como entidad, y su migración."""

from __future__ import annotations

import asyncio
import uuid
from collections.abc import Awaitable, Callable, Iterator
from typing import Any

import pytest
from pytest_bdd import given, scenarios, then, when
from sqlalchemy import text

from src.identidad.entities.comision import Comision
from src.identidad.entities.errors import (
    ComisionCerrada,
    ComisionDeshabilitada,
    InscripcionNoActiva,
    YaCursaLaMateria,
)
from src.identidad.entities.inscripcion import EstadoInscripcion, Inscripcion
from src.identidad.entities.invitacion import Invitacion
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.repositories.comision_query_repository import (
    SQLAlchemyComisionQueryRepository,
)
from src.identidad.frameworks.repositories.comision_repository import SQLAlchemyComisionRepository
from src.identidad.frameworks.repositories.inscripcion_repository import (
    SQLAlchemyInscripcionRepository,
)
from src.identidad.frameworks.repositories.invitacion_repository import (
    SQLAlchemyInvitacionRepository,
)
from src.identidad.frameworks.repositories.usuario_repository import SQLAlchemyUsuarioRepository
from src.identidad.frameworks.security.password_hasher import BcryptPasswordHasher
from src.identidad.use_cases.alta_de_estudiante import AltaDeEstudiante
from src.identidad.use_cases.autoregistrar_estudiante import AutoregistrarEstudianteUseCase
from src.identidad.use_cases.dar_de_baja_inscripcion import DarDeBajaInscripcionUseCase
from src.identidad.use_cases.eliminar_comision import EliminarComisionUseCase
from src.identidad.use_cases.inscribir import InscribirUseCase
from src.identidad.use_cases.listar_materias_del_estudiante import (
    ListarMateriasDelEstudianteUseCase,
)
from src.identidad.use_cases.registrar_estudiante import RegistrarEstudianteUseCase
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import unidad_de_trabajo
from src.shared.frameworks.reloj import RelojDelSistema
from tests.step_defs.actividad_evaluativa._eliminacion_api import limpiar
from tests.unit.inc1._fakes import FakeEvaluacionConsultaPort, FakeMateriaPort
from tests.unit.inc9._base_descartable import BaseDescartable

pytestmark = pytest.mark.historia("US-13.1.1")

scenarios("../../features/identidad/US-13.1.1-inscripcion-como-entidad.feature")

ISW, GP = uuid.uuid4(), uuid.uuid4()


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


@pytest.fixture
def context() -> Iterator[dict[str, Any]]:
    """Estado del escenario; borra la base de migraciones si el escenario creó una."""
    estado: dict[str, Any] = {}
    yield estado
    if "base" in estado:
        estado["base"].borrar()


async def _vaciar() -> None:
    """Las invitaciones van primero: referencian comisiones y `limpiar` no las borra."""
    async with unidad_de_trabajo() as session:
        await session.execute(text("DELETE FROM invitacion"))
    await limpiar()


@pytest.fixture(autouse=True)
def base_limpia():
    run(_vaciar())
    yield
    run(_vaciar())


def _en_base(operacion: Callable[[Any], Awaitable[Any]]) -> Any:
    """Corre `operacion(session)` en una unidad de trabajo propia."""

    async def _correr():
        async with unidad_de_trabajo() as session:
            return await operacion(session)

    return run(_correr())


def _nueva_comision(materia_id: uuid.UUID, *, activa: bool = True, cerrada: bool = False):
    async def _crear(session):
        usuarios = SQLAlchemyUsuarioRepository(session)
        admin = Usuario.crear("Admin", f"a.{uuid.uuid4()}@x.com", "hash", TipoPerfil.ADMINISTRADOR)
        await usuarios.guardar(admin)
        comision = Comision.crear(materia_id, "lu 10-12", admin.id)
        comision.activa = activa
        repositorio = SQLAlchemyComisionRepository(session)
        await repositorio.guardar(comision)
        comision.cerrada = cerrada
        await repositorio.actualizar(comision)
        return comision.id

    return _en_base(_crear)


def _nuevo_estudiante() -> uuid.UUID:
    async def _crear(session):
        usuario = Usuario.crear_estudiante("Ana", f"e.{uuid.uuid4()}@x.com", "hash")
        await SQLAlchemyUsuarioRepository(session).guardar(usuario)
        return usuario.id

    return _en_base(_crear)


async def _inscribir(session, estudiante: uuid.UUID, comision: uuid.UUID) -> Inscripcion:
    caso = InscribirUseCase(
        SQLAlchemyComisionRepository(session),
        SQLAlchemyInscripcionRepository(session),
        RelojDelSistema(),
    )
    return await caso.execute(estudiante, comision)


def _anotar(estudiante: uuid.UUID, comision: uuid.UUID) -> None:
    _en_base(lambda s: _inscribir(s, estudiante, comision))


def _dejar(estudiante: uuid.UUID, comision: uuid.UUID) -> None:
    caso = lambda s: DarDeBajaInscripcionUseCase(  # noqa: E731
        SQLAlchemyInscripcionRepository(s), RelojDelSistema()
    ).execute(estudiante, comision, por=estudiante)
    _en_base(caso)


def _inscripcion(estudiante: uuid.UUID, comision: uuid.UUID) -> Inscripcion | None:
    return _en_base(lambda s: SQLAlchemyInscripcionRepository(s).obtener(estudiante, comision))


def _cerrar_en_base(comision: uuid.UUID) -> None:
    async def _cerrar(session):
        await session.execute(
            text("UPDATE comision SET cerrada = true WHERE id = :id"), {"id": comision}
        )

    _en_base(_cerrar)


def _intentar(context: dict[str, Any], accion: Callable[[], None]) -> None:
    context["error"] = None
    try:
        accion()
    except (
        YaCursaLaMateria,
        ComisionCerrada,
        ComisionDeshabilitada,
        InscripcionNoActiva,
    ) as error:
        context["error"] = error


def _activa(context: dict[str, Any], clave: str) -> bool:
    inscripcion = _inscripcion(context["estudiante"], context[clave])
    return inscripcion is not None and inscripcion.esta_activa


# --- A. Anotarse ---


@given("un estudiante inscripto en una comisión abierta de Ingeniería de Software")
def inscripto_en_isw(context):
    context["estudiante"], context["a"] = _nuevo_estudiante(), _nueva_comision(ISW)
    _anotar(context["estudiante"], context["a"])


@when("se lo inscribe en una comisión abierta de Gestión de Proyectos")
def anotar_en_gp(context):
    context["b"] = _nueva_comision(GP)
    _anotar(context["estudiante"], context["b"])


@then("tiene dos inscripciones activas, una en cada comisión")
def dos_activas(context):
    assert _activa(context, "a") and _activa(context, "b")


@given("un estudiante inscripto en la comisión A, abierta, de Ingeniería de Software")
def inscripto_en_a(context):
    inscripto_en_isw(context)


@when("se lo inscribe en la comisión B, abierta, de Ingeniería de Software")
@when("se lo inscribe en la comisión B, abierta, de la misma materia")
def anotar_en_b(context):
    context["b"] = _nueva_comision(ISW)
    _intentar(context, lambda: _anotar(context["estudiante"], context["b"]))


@then("se rechaza porque ya cursa la materia y sigue inscripto solo en A")
def rechazo_por_materia(context):
    assert isinstance(context["error"], YaCursaLaMateria)
    assert _activa(context, "a")
    assert _inscripcion(context["estudiante"], context["b"]) is None


@given("un estudiante inscripto en la comisión A de Ingeniería de Software, ya cerrada")
def inscripto_en_a_cerrada(context):
    inscripto_en_isw(context)
    _cerrar_en_base(context["a"])


@then("queda inscripto en B y conserva su inscripción en A")
def recursa(context):
    assert context["error"] is None
    assert _activa(context, "a") and _activa(context, "b")


@given("un estudiante sin inscripciones y dos comisiones abiertas de la misma materia")
def dos_comisiones(context):
    context["estudiante"] = _nuevo_estudiante()
    context["a"], context["b"] = _nueva_comision(ISW), _nueva_comision(ISW)


@when("llegan a la vez un pedido para anotarlo en cada una")
def pedidos_simultaneos(context):
    async def _pedido(comision: uuid.UUID) -> None:
        async with unidad_de_trabajo() as session:
            await _inscribir(session, context["estudiante"], comision)
            await asyncio.sleep(0.2)  # la otra transacción llega con esta todavía abierta

    async def _los_dos():
        return await asyncio.gather(
            _pedido(context["a"]), _pedido(context["b"]), return_exceptions=True
        )

    context["resultados"] = run(_los_dos())


@then("se acepta uno solo y el otro se rechaza porque ya cursa la materia")
def uno_solo(context):
    tipos = sorted(type(r).__name__ for r in context["resultados"])
    assert tipos == ["NoneType", "YaCursaLaMateria"]
    assert _activa(context, "a") != _activa(context, "b")


@given("un estudiante y una comisión cerrada")
def con_comision_cerrada(context):
    context["estudiante"], context["a"] = _nuevo_estudiante(), _nueva_comision(ISW, cerrada=True)


@given("un estudiante y una comisión deshabilitada")
def con_comision_deshabilitada(context):
    context["estudiante"], context["a"] = _nuevo_estudiante(), _nueva_comision(ISW, activa=False)


@when("se lo inscribe en esa comisión")
def anotar_en_esa(context):
    _intentar(context, lambda: _anotar(context["estudiante"], context["a"]))


@then("se rechaza porque la comisión está cerrada")
def rechazo_por_cerrada(context):
    assert isinstance(context["error"], ComisionCerrada)


@then("se rechaza porque la comisión está deshabilitada")
def rechazo_por_deshabilitada(context):
    assert isinstance(context["error"], ComisionDeshabilitada)


# --- B. Dejar la materia ---


@given("un estudiante con una inscripción activa en la comisión A")
def con_inscripcion_activa(context):
    inscripto_en_isw(context)


@when("se la da de baja")
def dar_de_baja(context):
    _dejar(context["estudiante"], context["a"])


@then("la inscripción queda de baja, con la fecha y quién lo hizo")
def queda_de_baja(context):
    inscripcion = _inscripcion(context["estudiante"], context["a"])
    assert inscripcion is not None
    assert inscripcion.estado is EstadoInscripcion.DE_BAJA
    assert inscripcion.baja_en is not None
    assert inscripcion.baja_por == context["estudiante"]


@then("el estudiante puede anotarse en otra comisión abierta de la misma materia")
def puede_otra(context):
    context["b"] = _nueva_comision(ISW)
    _anotar(context["estudiante"], context["b"])
    assert _activa(context, "b")


@given("un estudiante que dejó la comisión A, todavía abierta")
@given("un estudiante con la inscripción en A ya dada de baja")
def dejo_a(context):
    inscripto_en_isw(context)
    _dejar(context["estudiante"], context["a"])


@when("se lo vuelve a inscribir en A")
def volver_a_a(context):
    _anotar(context["estudiante"], context["a"])


@then("se reactiva la misma inscripción y no se crea otra")
def misma_inscripcion(context):
    assert _activa(context, "a")

    async def _cuantas(session):
        return await session.scalar(
            text("SELECT count(*) FROM inscripcion WHERE estudiante_id = :id"),
            {"id": context["estudiante"]},
        )

    assert _en_base(_cuantas) == 1


@when("se la vuelve a dar de baja")
def dar_de_baja_otra_vez(context):
    _intentar(context, lambda: _dejar(context["estudiante"], context["a"]))


@then("se rechaza porque la inscripción no está activa")
def rechazo_por_no_activa(context):
    assert isinstance(context["error"], InscripcionNoActiva)


# --- C. Lo que ya existía sigue funcionando ---


@given("una comisión con dos estudiantes, uno con la inscripción dada de baja")
def comision_con_uno_de_baja(context):
    context["a"] = _nueva_comision(ISW)
    context["estudiante"], context["otro"] = _nuevo_estudiante(), _nuevo_estudiante()
    _anotar(context["estudiante"], context["a"])
    _anotar(context["otro"], context["a"])
    _dejar(context["otro"], context["a"])


@when("se listan sus estudiantes y los destinatarios de sus avisos")
def listar(context):
    async def _listar(session):
        consultas = SQLAlchemyComisionQueryRepository(session)
        return (
            [e.id for e in await consultas.listar_estudiantes(context["a"])],
            [e.id for e in await consultas.listar_estudiantes_con_email(context["a"])],
        )

    context["listados"] = _en_base(_listar)


@then("solo aparece el que tiene la inscripción activa")
def solo_el_activo(context):
    assert context["listados"] == ([context["estudiante"]], [context["estudiante"]])


@given("una comisión cuya única inscripción está dada de baja")
def comision_con_solo_bajas(context):
    dejo_a(context)


@when("el administrador la elimina")
def eliminar(context):
    _en_base(
        lambda s: EliminarComisionUseCase(
            SQLAlchemyComisionRepository(s),
            SQLAlchemyComisionQueryRepository(s),
            SQLAlchemyInvitacionRepository(s),
            FakeEvaluacionConsultaPort(),
        ).execute(context["a"])
    )


@then("queda deshabilitada y la inscripción se conserva")
def deshabilitada(context):
    comision = _en_base(lambda s: SQLAlchemyComisionRepository(s).obtener_por_id(context["a"]))
    assert comision is not None and not comision.activa
    assert _inscripcion(context["estudiante"], context["a"]) is not None


@given("una comisión abierta")
def una_comision_abierta(context):
    context["a"] = _nueva_comision(ISW)


@when("un estudiante se autoregistra en ella")
def autoregistro(context):
    usuario, _ = _en_base(
        lambda s: AutoregistrarEstudianteUseCase(
            SQLAlchemyUsuarioRepository(s),
            BcryptPasswordHasher(),
            SQLAlchemyComisionRepository(s),
            AltaDeEstudiante(SQLAlchemyUsuarioRepository(s), SQLAlchemyInscripcionRepository(s)),
        ).execute("Ana", "ana.auto@fiuner.edu.ar", "ClaveSegura#1", context["a"])
    )
    context["estudiante"] = usuario.id


@then("queda con una inscripción activa en esa comisión")
def activa_en_esa(context):
    assert _activa(context, "a")


@then("ve la materia de esa comisión, igual que antes")
def ve_su_materia(context):
    materias = FakeMateriaPort()
    materias.agregar(ISW, "Ingeniería de Software")
    vistas = _en_base(
        lambda s: ListarMateriasDelEstudianteUseCase(
            SQLAlchemyUsuarioRepository(s), SQLAlchemyInscripcionRepository(s), materias
        ).execute(context["estudiante"])
    )
    assert [m.id for m in vistas] == [ISW]


@given("una invitación vigente de una comisión abierta")
def invitacion_vigente(context):
    context["a"] = _nueva_comision(ISW)

    async def _crear(session):
        docente = Usuario.crear("Doc", "doc.inv@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        await SQLAlchemyUsuarioRepository(session).guardar(docente)
        invitacion = Invitacion.crear(context["a"], docente.id)
        await SQLAlchemyInvitacionRepository(session).guardar(invitacion)
        return invitacion.token

    context["token"] = _en_base(_crear)


@when("un estudiante se registra con esa invitación")
def registro_por_invitacion(context):
    usuario, *_ = _en_base(
        lambda s: RegistrarEstudianteUseCase(
            SQLAlchemyInvitacionRepository(s),
            SQLAlchemyUsuarioRepository(s),
            BcryptPasswordHasher(),
            SQLAlchemyComisionRepository(s),
            AltaDeEstudiante(SQLAlchemyUsuarioRepository(s), SQLAlchemyInscripcionRepository(s)),
        ).execute(context["token"], "Ana", "ana.inv@fiuner.edu.ar", "ClaveSegura#1")
    )
    context["estudiante"] = usuario.id


# --- D. Migración ---

ANTERIOR = "c4d6f8b0a2e5"


def _migrar(context: dict[str, Any], destino: str) -> None:
    resultado = context["base"].alembic("upgrade", destino)
    assert resultado.returncode == 0, resultado.stderr[-800:]


def _base_anterior_con_datos(context: dict[str, Any]) -> None:
    """Base en la revisión anterior, con un estudiante en una comisión abierta y otro en una cerrada."""
    base = context["base"] = BaseDescartable()
    base.crear()
    _migrar(context, ANTERIOR)
    admin, abierta, cerrada = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    context["esperadas"] = {uuid.uuid4(): abierta, uuid.uuid4(): cerrada}
    cuenta = (
        "INSERT INTO usuario (id, nombre, email, password_hash, bloqueada,"
        " intentos_fallidos_login, intentos_fallidos_password, creado_en, deshabilitada)"
        " VALUES ('{0}', 'X', '{0}@x.com', 'h', false, 0, 0, now(), false);"
    )
    sql = cuenta.format(admin) + f"INSERT INTO administrador (id) VALUES ('{admin}');"
    for comision, esta_cerrada in ((abierta, "false"), (cerrada, "true")):
        sql += (
            "INSERT INTO comision (id, materia_id, horario, administrador_id, activa, cerrada)"
            f" VALUES ('{comision}', '{uuid.uuid4()}', 'lu', '{admin}', true, {esta_cerrada});"
        )
    for estudiante, comision in context["esperadas"].items():
        sql += cuenta.format(estudiante)
        sql += f"INSERT INTO estudiante (id, comision_id) VALUES ('{estudiante}', '{comision}');"
    base.consulta(sql)
    assert base.consulta("SELECT count(*) FROM estudiante") == "2"


@given("una base de la versión anterior con estudiantes en comisiones abiertas y cerradas")
def base_anterior(context):
    _base_anterior_con_datos(context)


@when("se aplica la migración")
def aplicar(context):
    _migrar(context, "d5e7a9c1b3f6")


@then("cada estudiante tiene una sola inscripción, activa, en la comisión que tenía")
def inscripciones_migradas(context):
    filas = context["base"].consulta(
        "SELECT estudiante_id || ' ' || comision_id || ' ' || estado FROM inscripcion"
    )
    esperadas = {f"{e} {c} activa" for e, c in context["esperadas"].items()}
    assert set(filas.splitlines()) == esperadas


@given("una base migrada con un estudiante inscripto en dos materias")
def base_con_dos_inscripciones(context):
    _base_anterior_con_datos(context)
    _migrar(context, "d5e7a9c1b3f6")
    estudiante, otra = list(context["esperadas"])[0], list(context["esperadas"].values())[1]
    context["base"].consulta(
        "INSERT INTO inscripcion (estudiante_id, comision_id, estado, inscripta_en)"
        f" VALUES ('{estudiante}', '{otra}', 'activa', now())"
    )


@when("se intenta deshacer la migración")
def deshacer(context):
    context["resultado"] = context["base"].alembic("downgrade", ANTERIOR)


@then("se niega explicando por qué y no se pierde ninguna inscripción")
def se_niega(context):
    assert context["resultado"].returncode != 0
    assert "No se puede volver atrás" in context["resultado"].stderr
    assert context["base"].consulta("SELECT count(*) FROM inscripcion") == "3"
    assert context["base"].revision_actual() == "d5e7a9c1b3f6"
