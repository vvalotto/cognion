"""Steps BDD de `US-13.1.2`: rendir, informes y cierre con varias inscripciones, contra la API."""

from __future__ import annotations

import asyncio
import uuid
from collections.abc import Awaitable, Callable
from datetime import UTC, datetime
from typing import Any

import pytest
from pytest_bdd import given, scenarios, then, when
from sqlalchemy import text

from src.actividad_evaluativa.frameworks.adapters.constancia_pdf_port_fpdf import (
    ConstanciaPdfPortFpdf,
)
from src.identidad.entities.comision import Comision
from src.identidad.entities.inscripcion import Inscripcion
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.repositories.comision_repository import SQLAlchemyComisionRepository
from src.identidad.frameworks.repositories.inscripcion_repository import (
    SQLAlchemyInscripcionRepository,
)
from src.identidad.frameworks.repositories.usuario_repository import SQLAlchemyUsuarioRepository
from src.identidad.use_cases.dar_de_baja_inscripcion import DarDeBajaInscripcionUseCase
from src.notificaciones.frameworks.adapters.smtp_canal_envio import SmtpCanalEnvio
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import unidad_de_trabajo
from src.shared.frameworks.reloj import RelojDelSistema
from tests.integration.inc6._helpers import (
    headers_de,
    headers_docente_de_comision,
    preparar_sesion,
)
from tests.step_defs.actividad_evaluativa._eliminacion_api import (
    Aula,
    crear_actividad,
    limpiar,
    pedir,
)

pytestmark = pytest.mark.historia("US-13.1.2")

scenarios("../../features/transversal/US-13.1.2-el-resto-del-sistema-lee-inscripciones.feature")


def run(coro):
    """pytest-bdd no soporta step functions `async def` (`ADR-018`)."""
    return asyncio.run(coro)


def _en_base(operacion: Callable[[Any], Awaitable[Any]]) -> Any:
    async def _correr():
        async with unidad_de_trabajo() as session:
            return await operacion(session)

    return run(_correr())


def _sql(sentencia: str, **parametros: Any) -> list[Any]:
    async def _ejecutar(session):
        resultado = await session.execute(text(sentencia), parametros)
        return list(resultado.all()) if resultado.returns_rows else []

    return _en_base(_ejecutar)


def _vaciar() -> None:
    _sql("DELETE FROM invitacion")
    _sql("DELETE FROM resultado_de_cierre")
    run(limpiar())


@pytest.fixture(autouse=True)
def base_limpia():
    _vaciar()
    yield
    _vaciar()


@pytest.fixture(autouse=True)
def correos(monkeypatch) -> list[str]:
    """Destinatario de cada correo que la aplicación intenta enviar."""
    enviados: list[str] = []

    async def enviar(self, destinatario_email, asunto, cuerpo, materia_id=None):
        enviados.append(destinatario_email)

    monkeypatch.setattr(SmtpCanalEnvio, "enviar", enviar)
    return enviados


class Mundo:
    """Materias, comisiones con su docente, un estudiante y lo que fue rindiendo."""

    def __init__(self) -> None:
        self.comisiones: dict[str, str] = {}
        self.materias: dict[str, str] = {}
        self.sesiones: dict[str, str] = {}
        self.actividades: dict[str, str] = {}
        self.evaluaciones: dict[str, str] = {}
        self.respuestas: dict[str, Any] = {}
        self.estudiante_id = uuid.UUID(int=0)
        self.estudiante: dict[str, str] = {}
        self.email = ""

    # --- armado ---

    def con_materia(self, clave: str) -> Mundo:
        """Materia con preguntas y la comisión `clave`, con docente y una sesión en espera."""
        sesion, comision = run(preparar_sesion(cantidad_preguntas=3))
        materia = _sql("SELECT materia_id FROM comision WHERE id = CAST(:c AS uuid)", c=comision)
        self.comisiones[clave] = comision
        self.materias[clave] = str(materia[0][0])
        self.sesiones[clave] = sesion
        return self

    def con_otra_comision(self, clave: str, de: str) -> Mundo:
        """Otra comisión de la materia de `de`, con su propio docente y su sesión en espera."""
        materia = self.materias[de]

        async def _crear(session):
            usuarios = SQLAlchemyUsuarioRepository(session)
            admin = Usuario.crear("Admin", f"a.{uuid.uuid4()}@x.com", "h", TipoPerfil.ADMINISTRADOR)
            docente = Usuario.crear("Docente", f"d.{uuid.uuid4()}@x.com", "h", TipoPerfil.DOCENTE)
            await usuarios.guardar(admin)
            await usuarios.guardar(docente)
            repositorio = SQLAlchemyComisionRepository(session)
            comision = Comision.crear(uuid.UUID(materia), f"horario {clave}", admin.id)
            await repositorio.guardar(comision)
            comision.asignar_docente(docente.id)
            await repositorio.actualizar(comision)
            return str(comision.id)

        self.comisiones[clave] = _en_base(_crear)
        self.materias[clave] = materia
        creada = run(
            pedir(
                "POST",
                "/sesiones-en-vivo",
                self.docente(clave),
                json={
                    "comision_id": self.comisiones[clave],
                    "cantidad_preguntas": 1,
                    "tiempo_limite_por_pregunta_segundos": 30,
                },
            )
        )
        assert creada.status_code == 201, creada.text
        self.sesiones[clave] = creada.json()["id"]
        return self

    def nuevo_estudiante(self) -> Mundo:
        self.estudiante_id, self.estudiante, self.email = _crear_estudiante()
        return self

    def inscribir(self, clave: str, estudiante_id: uuid.UUID | None = None) -> Mundo:
        quien = estudiante_id or self.estudiante_id
        comision = uuid.UUID(self.comisiones[clave])
        _en_base(
            lambda s: SQLAlchemyInscripcionRepository(s).guardar(
                Inscripcion(quien, comision, datetime.now(UTC))
            )
        )
        return self

    def dejar(self, clave: str) -> Mundo:
        comision = uuid.UUID(self.comisiones[clave])
        _en_base(
            lambda s: DarDeBajaInscripcionUseCase(
                SQLAlchemyInscripcionRepository(s), RelojDelSistema()
            ).execute(self.estudiante_id, comision, por=self.estudiante_id)
        )
        return self

    def cerrar_por_base(self, clave: str) -> Mundo:
        _sql(
            "UPDATE comision SET cerrada = true WHERE id = CAST(:c AS uuid)",
            c=self.comisiones[clave],
        )
        return self

    def actividad(self, nombre: str, *claves: str) -> str:
        """Actividad abierta dirigida a `claves`, creada por un docente asignado a todas."""

        async def _coordinador(session):
            docente = Usuario.crear("Coord", f"c.{uuid.uuid4()}@x.com", "h", TipoPerfil.DOCENTE)
            await SQLAlchemyUsuarioRepository(session).guardar(docente)
            for clave in claves:
                await session.execute(
                    text(
                        "INSERT INTO comision_docentes (comision_id, docente_id) "
                        "VALUES (CAST(:c AS uuid), :d)"
                    ),
                    {"c": self.comisiones[clave], "d": docente.id},
                )
            return docente.id

        coordinador = _en_base(_coordinador)
        headers = headers_de(coordinador, TipoPerfil.DOCENTE)
        aula = Aula(
            materia_id=self.materias[claves[0]],
            comision_id=self.comisiones[claves[0]],
            sesion_id="",
            docente=headers,
            estudiantes=[],
        )
        actividad_id = run(
            crear_actividad(aula, titulo=nombre, comisiones=[self.comisiones[c] for c in claves])
        )
        _sql("DELETE FROM comision_docentes WHERE docente_id = :d", d=coordinador)
        self.actividades[nombre] = actividad_id
        return actividad_id

    # --- acciones ---

    def docente(self, clave: str) -> dict[str, str]:
        return run(headers_docente_de_comision(self.comisiones[clave]))

    def iniciar(self, nombre: str) -> Any:
        return run(
            pedir(
                "POST",
                "/evaluaciones",
                self.estudiante,
                json={"actividad_id": self.actividades[nombre]},
            )
        )

    def finalizar(self, evaluacion_id: str) -> Any:
        return run(pedir("POST", f"/evaluaciones/{evaluacion_id}/finalizar", self.estudiante))

    def rendir(self, nombre: str) -> str:
        iniciada = self.iniciar(nombre)
        assert iniciada.status_code in (200, 201), iniciada.text
        evaluacion_id = iniciada.json()["id"]
        finalizada = self.finalizar(evaluacion_id)
        assert finalizada.status_code == 200, finalizada.text
        self.evaluaciones[nombre] = evaluacion_id
        return evaluacion_id

    def mis_actividades(self, clave: str) -> dict[str, dict]:
        respuesta = run(
            pedir(
                "GET",
                "/actividades/mis-actividades",
                self.estudiante,
                params={"materia_id": self.materias[clave]},
            )
        )
        assert respuesta.status_code == 200, respuesta.text
        return {item["id"]: item for item in respuesta.json()}

    def unirse(self, clave: str) -> Any:
        return run(
            pedir("POST", f"/sesiones-en-vivo/{self.sesiones[clave]}/unirse", self.estudiante)
        )

    def jugar_y_finalizar_sesion(self, clave: str) -> None:
        """El estudiante se une y el docente lleva la sesión de `clave` hasta el final."""
        assert self.unirse(clave).status_code == 200
        docente, sesion = self.docente(clave), self.sesiones[clave]
        for paso in ("iniciar", "mostrar-opciones", "cerrar-pregunta", "finalizar"):
            respuesta = run(pedir("POST", f"/sesiones-en-vivo/{sesion}/{paso}", docente))
            assert respuesta.status_code == 200, f"{paso}: {respuesta.text}"

    def cerrar_comision(self, clave: str) -> dict:
        """Termina lo que esté abierto, cierra la comisión por la API y devuelve su resultado."""
        docente = self.docente(clave)
        cancelada = run(
            pedir("POST", f"/sesiones-en-vivo/{self.sesiones[clave]}/cancelar", docente)
        )
        assert cancelada.status_code == 200, cancelada.text
        _sql("DELETE FROM comision_docentes WHERE docente_id NOT IN (SELECT id FROM docente)")
        cerrada = run(pedir("POST", f"/comisiones/{self.comisiones[clave]}/cerrar", docente))
        assert cerrada.status_code == 200, cerrada.text
        resultado = run(
            pedir("GET", f"/analytics/comisiones/{self.comisiones[clave]}/resultado-final", docente)
        )
        assert resultado.status_code == 200, resultado.text
        return resultado.json()

    def cerrar_actividad(self, nombre: str, clave: str) -> None:
        respuesta = run(
            pedir("POST", f"/actividades/{self.actividades[nombre]}/cerrar", self.docente(clave))
        )
        assert respuesta.status_code == 200, respuesta.text

    def informe(self, clave: str, ruta: str, **parametros: Any) -> Any:
        respuesta = run(
            pedir(
                "GET",
                f"/analytics/materias/{self.materias[clave]}/{ruta}",
                self.docente(clave),
                params=parametros,
            )
        )
        assert respuesta.status_code == 200, respuesta.text
        return respuesta.json()

    def mi_desempeno(self, clave: str, **parametros: Any) -> Any:
        return run(
            pedir(
                "GET",
                f"/analytics/materias/{self.materias[clave]}/mi-desempeno",
                self.estudiante,
                params=parametros,
            )
        )


def _crear_estudiante() -> tuple[uuid.UUID, dict[str, str], str]:
    usuario = Usuario.crear_estudiante("Ana", f"e.{uuid.uuid4()}@x.com", "h")
    _en_base(lambda s: SQLAlchemyUsuarioRepository(s).guardar(usuario))
    return usuario.id, headers_de(usuario.id, TipoPerfil.ESTUDIANTE), usuario.email


@pytest.fixture
def m() -> Mundo:
    return Mundo()


def _recursa(m: Mundo) -> Mundo:
    """Rindió `en A`, A se cerró, y ahora cursa B de la misma materia, donde hay `en B`."""
    m.con_materia("A").con_otra_comision("B", de="A").nuevo_estudiante().inscribir("A")
    m.actividad("en A", "A")
    m.rendir("en A")
    m.cerrar_por_base("A").inscribir("B")
    m.actividad("en B", "B")
    return m


def _dos_materias(m: Mundo) -> Mundo:
    return m.con_materia("A").con_materia("G").nuevo_estudiante().inscribir("A").inscribir("G")


# --- A. Rendir ---


@given(
    "un estudiante inscripto en una comisión abierta de Ingeniería de Software y en otra de "
    "Gestión de Proyectos"
)
def inscripto_en_dos_materias(m):
    _dos_materias(m)


@given("una actividad abierta dirigida a cada una de esas comisiones")
def una_actividad_por_comision(m):
    m.actividad("de A", "A")
    m.actividad("de G", "G")


@when("lista sus actividades")
def lista_sus_actividades(m):
    m.respuestas["listados"] = {"de A": m.mis_actividades("A"), "de G": m.mis_actividades("G")}


@then("ve la actividad de cada materia y puede iniciar las dos")
def ve_e_inicia_las_dos(m):
    for nombre, listado in m.respuestas["listados"].items():
        assert set(listado) == {m.actividades[nombre]}
        assert m.iniciar(nombre).status_code in (200, 201)


@given(
    "un estudiante inscripto en la comisión A, cerrada, y en la comisión G, abierta, de otra materia"
)
def a_cerrada_g_abierta(m):
    _dos_materias(m).cerrar_por_base("A")


@when("inicia una actividad dirigida a G")
def inicia_en_g(m):
    m.actividad("de G", "G")
    m.respuestas["inicio"] = m.iniciar("de G")


@then("puede rendirla")
def puede_rendirla(m):
    inicio = m.respuestas["inicio"]
    assert inicio.status_code in (200, 201), inicio.text
    assert m.finalizar(inicio.json()["id"]).status_code == 200


@given("un estudiante que recursa: inscripto en A, cerrada, y en B, abierta, de la misma materia")
def recursa_sin_rendir(m):
    m.con_materia("A").con_otra_comision("B", de="A").nuevo_estudiante()
    m.inscribir("A").cerrar_por_base("A").inscribir("B")


@when("lista las actividades de la materia e intenta iniciar una dirigida solo a A")
def lista_e_intenta_en_a(m):
    _sql("UPDATE comision SET cerrada = false WHERE id = CAST(:c AS uuid)", c=m.comisiones["A"])
    m.actividad("de A", "A")
    m.cerrar_por_base("A")
    m.respuestas["listado"] = m.mis_actividades("A")
    m.respuestas["inicio"] = m.iniciar("de A")


@then("la ve marcada como de comisión cerrada")
def marcada_cerrada(m):
    assert m.respuestas["listado"][m.actividades["de A"]]["comision_cerrada"] is True


@then("el inicio se rechaza porque la comisión está cerrada")
def rechazo_por_cerrada(m):
    inicio = m.respuestas["inicio"]
    assert inicio.status_code in (403, 409, 422), inicio.text
    assert "cerrada" in inicio.text.lower()


@given("un estudiante que dejó la comisión A")
def dejo_a(m):
    m.con_materia("A").nuevo_estudiante().inscribir("A").dejar("A")


@when("intenta iniciar una actividad dirigida solo a A que no había empezado")
def intenta_sin_haber_empezado(m):
    m.actividad("de A", "A")
    m.respuestas["inicio"] = m.iniciar("de A")


@then("no la ve en su listado")
def no_la_ve(m):
    assert m.actividades["de A"] not in m.mis_actividades("A")


@then("el inicio se rechaza porque no pertenece a la actividad")
def rechazo_por_ajena(m):
    assert m.respuestas["inicio"].status_code == 403, m.respuestas["inicio"].text


@given("un estudiante con una evaluación en curso en una actividad de A")
def evaluacion_en_curso(m):
    m.con_materia("A").nuevo_estudiante().inscribir("A")
    m.actividad("de A", "A")
    iniciada = m.iniciar("de A")
    assert iniciada.status_code in (200, 201), iniciada.text
    m.evaluaciones["de A"] = iniciada.json()["id"]


@when("deja la materia")
def deja_la_materia(m):
    m.dejar("A")


@then("puede retomar esa evaluación y finalizarla")
def retoma_y_finaliza(m):
    retomada = m.iniciar("de A")
    assert retomada.status_code in (200, 201), retomada.text
    assert retomada.json()["id"] == m.evaluaciones["de A"]
    finalizada = m.finalizar(m.evaluaciones["de A"])
    assert finalizada.status_code == 200, finalizada.text


@given("una actividad dirigida a A y a B, ya finalizada por un estudiante de A")
def compartida_finalizada(m):
    m.con_materia("A").con_otra_comision("B", de="A").nuevo_estudiante().inscribir("A")
    m.actividad("compartida", "A", "B")
    m.rendir("compartida")


@when("el estudiante se cambia a B y lista sus actividades")
def se_cambia_a_b(m):
    m.dejar("A").inscribir("B")
    m.respuestas["listado"] = m.mis_actividades("B")


@then("la ve como rendida, con su evaluación anterior")
def la_ve_rendida(m):
    item = m.respuestas["listado"][m.actividades["compartida"]]
    assert item["evaluacion_id"] == m.evaluaciones["compartida"]


@then("no se le crea una evaluación nueva")
def no_hay_evaluacion_nueva(m):
    m.iniciar("compartida")
    iniciadas = _sql(
        "SELECT count(*) FROM events WHERE event_type = 'EvaluacionIniciada' "
        "AND payload->>'estudiante_id' = :e",
        e=str(m.estudiante_id),
    )
    assert iniciadas[0][0] == 1


# --- B. Sesiones en vivo ---


@given("un estudiante inscripto en A y en G, ambas abiertas")
def a_y_g_abiertas(m):
    _dos_materias(m)


@when("se une a una sesión en vivo de G")
def se_une_en_g(m):
    m.respuestas["union"] = m.unirse("G")


@then("queda unido")
def queda_unido(m):
    assert m.respuestas["union"].status_code == 200, m.respuestas["union"].text


@then("en su listado ve las sesiones de A y las de G")
def ve_sesiones_de_ambas(m):
    respuesta = run(pedir("GET", "/sesiones-en-vivo", m.estudiante))
    assert respuesta.status_code == 200, respuesta.text
    assert {s["id"] for s in respuesta.json()} == {m.sesiones["A"], m.sesiones["G"]}


@given("un estudiante inscripto solo en A")
def solo_en_a(m):
    m.con_materia("A").con_materia("G").nuevo_estudiante().inscribir("A")


@when("intenta unirse o acceder a una sesión en vivo de G")
def intenta_unirse_o_acceder(m):
    m.respuestas["rechazos"] = [
        m.unirse("G"),
        run(pedir("GET", f"/sesiones-en-vivo/{m.sesiones['G']}", m.estudiante)),
    ]


@then("se rechaza porque no pertenece a esa comisión")
def rechazo_por_comision_ajena(m):
    assert [r.status_code for r in m.respuestas["rechazos"]] == [403, 403]


@given("un estudiante inscripto en A, cerrada, y en G, abierta")
def a_cerrada_g_abierta_en_vivo(m):
    _dos_materias(m).cerrar_por_base("A")


@when("intenta unirse a una sesión en vivo de A")
def intenta_unirse_en_a(m):
    m.respuestas["union"] = m.unirse("A")


@then("se rechaza porque la comisión está cerrada")
def union_rechazada_por_cerrada(m):
    union = m.respuestas["union"]
    assert union.status_code in (403, 409, 422), union.text
    assert "cerrada" in union.text.lower()


# --- C. Lo que ve el docente ---


@given("un estudiante que rindió en A, cerrada, y recursa en B de la misma materia")
def rindio_en_a_recursa_en_b(m):
    _recursa(m)


@when("el docente de B pide desempeño, evolución, tasa de error y preguntas más falladas de B")
def pide_los_cuatro_informes(m):
    b = m.comisiones["B"]
    m.respuestas["desempeno"] = m.informe("B", f"comisiones/{b}/desempeno")
    m.respuestas["evolucion"] = m.informe("B", f"comisiones/{b}/evolucion-temporal")
    m.respuestas["tasa"] = m.informe("B", "tasa-error-por-tema", comision_id=b)
    m.respuestas["ranking"] = m.informe("B", "ranking-preguntas-falladas", comision_id=b)


@then("ninguno de los cuatro informes cuenta lo rendido en A")
def ninguno_cuenta_a(m):
    [fila] = m.respuestas["desempeno"]
    assert fila["porcentaje_aciertos_acumulado"] is None
    ids = {punto["actividad_id"] for punto in m.respuestas["evolucion"]}
    assert m.actividades["en A"] not in ids
    assert m.respuestas["tasa"] == []
    assert m.respuestas["ranking"] == []


@given("un estudiante que rindió y jugó en vivo en A con un docente, y recursa en B con otro")
def rindio_y_jugo_en_a(m):
    m.con_materia("A").con_otra_comision("B", de="A").nuevo_estudiante().inscribir("A")
    m.actividad("en A", "A")
    m.rendir("en A")
    m.jugar_y_finalizar_sesion("A")
    m.cerrar_por_base("A").inscribir("B")
    m.actividad("en B", "B")
    m.rendir("en B")
    m.jugar_y_finalizar_sesion("B")


@when("el docente de B consulta el desempeño y la evolución del estudiante en la materia")
def docente_de_b_consulta(m):
    base = f"estudiantes/{m.estudiante_id}"
    m.respuestas["desempeno"] = m.informe("B", f"{base}/desempeno")
    m.respuestas["evolucion"] = m.informe("B", f"{base}/evolucion-temporal")


@then("ve solo las evaluaciones de actividades de B y las sesiones en vivo de B")
def ve_solo_lo_de_b(m):
    desempeno = m.respuestas["desempeno"]
    assert [e["evaluacion_id"] for e in desempeno["evaluaciones"]] == [m.evaluaciones["en B"]]
    assert [s["sesion_id"] for s in desempeno["sesiones_en_vivo"]] == [m.sesiones["B"]]
    assert [p["actividad_id"] for p in m.respuestas["evolucion"]] == [m.actividades["en B"]]


@given("evaluaciones rendidas en actividades de A y de B, de la misma materia")
def rendidas_en_a_y_b(m):
    _recursa(m)
    m.rendir("en B")


@when("un docente asignado solo a B pide la tasa de error de la materia sin elegir comisión")
def pide_tasa_sin_comision(m):
    m.respuestas["tasa"] = m.informe("B", "tasa-error-por-tema")


@then("solo cuentan las evaluaciones de actividades de B")
def solo_cuentan_las_de_b(m):
    assert sum(fila["cantidad_respuestas"] for fila in m.respuestas["tasa"]) == 1


@given("una evaluación de una actividad dirigida solo a A")
def evaluacion_solo_de_a(m):
    _recursa(m)


@when("la pide un docente asignado solo a B, comisión en la que el estudiante recursa")
def la_pide_docente_de_b(m):
    m.respuestas["revision"] = run(
        pedir("GET", f"/evaluaciones/{m.evaluaciones['en A']}/revision", m.docente("B"))
    )


@then("se rechaza por falta de autorización")
def rechazo_por_autorizacion(m):
    assert m.respuestas["revision"].status_code == 403, m.respuestas["revision"].text


@given("un estudiante que rindió una actividad de A y después dejó la materia")
def rindio_y_dejo(m):
    m.con_materia("A").nuevo_estudiante().inscribir("A")
    m.actividad("en A", "A")
    m.rendir("en A")
    m.dejar("A")


@when("el docente de A pide la revisión de esa evaluación")
def docente_de_a_pide_revision(m):
    m.respuestas["revision"] = run(
        pedir("GET", f"/evaluaciones/{m.evaluaciones['en A']}/revision", m.docente("A"))
    )


@then("la obtiene")
def la_obtiene(m):
    assert m.respuestas["revision"].status_code == 200, m.respuestas["revision"].text


@given("una actividad dirigida a A y a B, con estudiantes en ambas")
def compartida_con_estudiantes(m):
    m.con_materia("A").con_otra_comision("B", de="A").nuevo_estudiante().inscribir("A")
    otro, _, _ = _crear_estudiante()
    m.inscribir("B", otro)
    m.respuestas["de B"] = str(otro)
    m.actividad("compartida", "A", "B")


@when("la consulta un docente asignado solo a B")
def consulta_completitud(m):
    respuesta = run(
        pedir(
            "GET",
            f"/analytics/actividades/{m.actividades['compartida']}/completitud",
            m.docente("B"),
        )
    )
    assert respuesta.status_code == 200, respuesta.text
    m.respuestas["completitud"] = respuesta.json()


@then("ve solo a los estudiantes de B")
def ve_solo_estudiantes_de_b(m):
    detalle = m.respuestas["completitud"]["detalle"]
    assert [fila["estudiante_id"] for fila in detalle] == [m.respuestas["de B"]]


# --- D. Mi desempeño ---


@given("un estudiante que rindió en A, cerrada, y en B, abierta, de la misma materia")
def rindio_en_a_y_b(m):
    _recursa(m)
    m.rendir("en B")


@when("pide su desempeño indicando la comisión A")
def pide_desempeno_de_a(m):
    m.respuestas["desempeno"] = m.mi_desempeno("A", comision_id=m.comisiones["A"])


@then("ve solo lo rendido en A")
def ve_solo_a(m):
    respuesta = m.respuestas["desempeno"]
    assert respuesta.status_code == 200, respuesta.text
    assert [e["evaluacion_id"] for e in respuesta.json()["evaluaciones"]] == [
        m.evaluaciones["en A"]
    ]


@when("pide su desempeño en la materia sin indicar comisión")
def pide_desempeno_sin_comision(m):
    m.respuestas["desempeno"] = m.mi_desempeno("A")


@then("ve lo rendido en las dos, igual que hoy")
def ve_las_dos(m):
    respuesta = m.respuestas["desempeno"]
    assert respuesta.status_code == 200, respuesta.text
    assert {e["evaluacion_id"] for e in respuesta.json()["evaluaciones"]} == {
        m.evaluaciones["en A"],
        m.evaluaciones["en B"],
    }


@given("un estudiante sin inscripción, ni activa ni de baja, en la comisión C")
def sin_inscripcion_en_c(m):
    m.con_materia("A").con_otra_comision("C", de="A").nuevo_estudiante().inscribir("A")


@when("pide su desempeño indicando la comisión C")
def pide_desempeno_de_c(m):
    m.respuestas["revision"] = m.mi_desempeno("A", comision_id=m.comisiones["C"])


# --- E. Cierre, constancia, avisos y «Mis materias» ---


@given("una comisión con dos estudiantes, uno de los cuales la dejó después de rendir")
def dos_estudiantes_uno_dejo(m):
    m.con_materia("A").nuevo_estudiante().inscribir("A")
    m.actividad("en A", "A")
    m.rendir("en A")
    m.dejar("A")
    m.nuevo_estudiante().inscribir("A")
    m.rendir("en A")
    m.cerrar_actividad("en A", "A")


@when("se cierra la comisión")
def se_cierra(m):
    m.respuestas["resultado"] = m.cerrar_comision("A")


@then("el resultado final tiene una sola fila, la del que la siguió cursando")
def una_sola_fila(m):
    filas = m.respuestas["resultado"]["filas"]
    assert [fila["estudiante_id"] for fila in filas] == [str(m.estudiante_id)]


@given(
    "un estudiante que rindió en A una actividad compartida con B y otra solo de A, y se cambió a B"
)
def rindio_compartida_y_propia(m):
    m.con_materia("A").con_otra_comision("B", de="A").nuevo_estudiante().inscribir("A")
    m.actividad("compartida", "A", "B")
    m.actividad("solo A", "A")
    m.rendir("compartida")
    m.rendir("solo A")
    m.dejar("A").inscribir("B")
    m.cerrar_actividad("compartida", "B")


@when("se cierra la comisión B")
def se_cierra_b(m):
    m.respuestas["resultado"] = m.cerrar_comision("B")


@then("en su nota cuenta la actividad compartida y no la que era solo de A")
def cuenta_la_compartida(m):
    resultado = m.respuestas["resultado"]
    assert [a["id"] for a in resultado["actividades"]] == [m.actividades["compartida"]]
    assert [f["estudiante_id"] for f in resultado["filas"]] == [str(m.estudiante_id)]
    assert resultado["filas"][0]["evaluaciones"] is not None


@given("un estudiante inscripto en A de Ingeniería de Software y en G de Gestión de Proyectos")
def inscripto_en_a_y_g(m):
    _dos_materias(m)


@when("pide la constancia de una evaluación de una actividad de G")
def pide_constancia(m, monkeypatch):
    dibujadas: list[Any] = []

    async def generar(self, constancia):
        dibujadas.append(constancia)
        return b"%PDF-de-prueba"

    monkeypatch.setattr(ConstanciaPdfPortFpdf, "generar", generar)
    _sql("UPDATE comision SET horario = 'sa 8-10' WHERE id = CAST(:c AS uuid)", c=m.comisiones["G"])
    m.actividad("de G", "G")
    evaluacion_id = m.rendir("de G")
    respuesta = run(pedir("GET", f"/evaluaciones/{evaluacion_id}/constancia", m.estudiante))
    assert respuesta.status_code == 200, respuesta.text
    m.respuestas["constancia"] = dibujadas[0]


@then("la constancia muestra el horario de G")
def muestra_horario_de_g(m):
    assert m.respuestas["constancia"].comision == "sa 8-10"


@given("un estudiante inscripto en A y en G")
def en_a_y_en_g(m):
    _dos_materias(m)


@when("se abre una actividad dirigida solo a G")
def se_abre_en_g(m, correos):
    correos.clear()
    m.actividad("de G", "G")


@then("figura una vez entre los destinatarios, por G")
def figura_una_vez(m, correos):
    assert correos == [m.email]


@when("consulta sus materias")
def consulta_materias(m):
    respuesta = run(pedir("GET", "/identidad/estudiante/materias", m.estudiante))
    assert respuesta.status_code == 200, respuesta.text
    m.respuestas["materias"] = {materia["id"] for materia in respuesta.json()}


@then("ve las dos")
def ve_las_dos_materias(m):
    assert m.respuestas["materias"] == {m.materias["A"], m.materias["G"]}


# --- F. Nada cambia para quien cursa una sola ---


@given("un estudiante con una única inscripción activa, en una comisión abierta")
def una_sola_inscripcion(m):
    m.con_materia("A").nuevo_estudiante().inscribir("A")
    m.actividad("en A", "A")


@when("rinde una actividad de su comisión y consulta su desempeño")
def rinde_y_consulta(m):
    m.respuestas["antes"] = m.mis_actividades("A")
    m.rendir("en A")
    m.respuestas["despues"] = m.mis_actividades("A")
    m.respuestas["desempeno"] = m.mi_desempeno("A")


@then(
    "obtiene las mismas actividades, la misma evaluación y el mismo desempeño que antes del "
    "incremento"
)
def todo_igual(m):
    actividad = m.actividades["en A"]
    assert set(m.respuestas["antes"]) == set(m.respuestas["despues"]) == {actividad}
    assert m.respuestas["antes"][actividad]["comision_cerrada"] is False
    assert m.respuestas["despues"][actividad]["evaluacion_id"] == m.evaluaciones["en A"]
    respuesta = m.respuestas["desempeno"]
    assert respuesta.status_code == 200, respuesta.text
    assert respuesta.json()["resumen"]["cantidad_evaluaciones"] == 1
