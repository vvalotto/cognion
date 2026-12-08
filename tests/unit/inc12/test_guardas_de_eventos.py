"""Guardas de los eventos, Incremento 12, Iteración 3 (`DM-01`, `DM-02`, `DM-03`; `ADR-002`, enmienda del 2026-11-28).

La regla se escribe antes que el código que la cumple:

- **El formato de un evento se conoce en un solo módulo** (`entities/eventos*.py`). Los casos de uso y los agregados ya lo
  cumplen (`US-12.3.2`); las listas vacías no pueden crecer. Las consultas y Analytics todavía leen por clave: son
  excepciones que resuelve la Iteración 4 (`AC-03`).
- **Los eventos no importan a los agregados, y quien emite no lee el reloj del sistema** (`US-12.3.2`).
- **Cada evento persistido lleva la versión de su esquema** (`US-12.3.1`). No admite excepciones.
"""

from __future__ import annotations

import ast
from pathlib import Path

from src.actividad_evaluativa.entities.ports.event_store_port import EventoAlmacenado
from src.actividad_evaluativa.frameworks.db.models import EventoModel

RAIZ = Path(__file__).resolve().parents[3]
SRC = RAIZ / "src"
AE = "src/actividad_evaluativa"

# --- DM-01: quién arma lo que se persiste (llamadas a `EventoParaAlmacenar(...)`): nadie fuera del módulo de eventos -----
ARMAN_EVENTOS_PERSISTIDOS: dict[str, int] = {}

# --- DM-01 / DM-03: quién lee un payload por clave. Los agregados: ninguno (`US-12.3.2`) --------------------------------
LEEN_PAYLOAD_EN_AGREGADOS: dict[str, int] = {}
# Consultas y Analytics: pendiente de la Iteración 4 (`AC-03`).
LEEN_PAYLOAD_FUERA_DEL_DOMINIO: dict[str, int] = {
    f"{AE}/frameworks/repositories/actividad_query_repository.py": 1,
    f"{AE}/frameworks/repositories/estudiante_evaluaciones_query_repository.py": 1,
    f"{AE}/frameworks/repositories/evaluacion_activa_query_repository.py": 2,
    f"{AE}/frameworks/repositories/participantes_sesion_query_repository.py": 3,
    f"{AE}/frameworks/repositories/sesiones_en_vivo_query_repository.py": 6,
    "src/analytics/frameworks/adapters/evaluacion_desempeno_consulta_port_in_process.py": 12,
    "src/analytics/frameworks/adapters/sesion_en_vivo_desempeno_consulta_port_in_process.py": 4,
}
# No son eventos: el `payload` de un JWT.
PAYLOAD_QUE_NO_ES_DE_UN_EVENTO = ("src/shared/frameworks/security/jwt_pyjwt.py",)

# --- DM-03: agregados que dependen del registro del almacén: ninguno (`US-12.3.2`) -------------------------------------
AGREGADOS_QUE_CONOCEN_EL_ALMACEN: list[str] = []


def _es_modulo_de_eventos(ruta: Path) -> bool:
    return ruta.parent.name == "entities" and ruta.name.startswith("eventos")


def _es_payload(nodo: ast.expr) -> bool:
    return (isinstance(nodo, ast.Name) and nodo.id == "payload") or (
        isinstance(nodo, ast.Attribute) and nodo.attr == "payload"
    )


def contar_lecturas_de_payload(codigo: str) -> int:
    """Cantidad de `payload[...]` y `payload.get(...)` en un fuente."""
    cuenta = 0
    for nodo in ast.walk(ast.parse(codigo)):
        if isinstance(nodo, ast.Subscript) and _es_payload(nodo.value):
            cuenta += 1
        elif (
            isinstance(nodo, ast.Call)
            and isinstance(nodo.func, ast.Attribute)
            and nodo.func.attr == "get"
            and _es_payload(nodo.func.value)
        ):
            cuenta += 1
    return cuenta


def contar_eventos_armados(codigo: str) -> int:
    """Cantidad de llamadas `EventoParaAlmacenar(...)` en un fuente."""
    return sum(
        isinstance(n, ast.Call)
        and getattr(n.func, "id", getattr(n.func, "attr", None)) == "EventoParaAlmacenar"
        for n in ast.walk(ast.parse(codigo))
    )


def importa_el_registro_del_almacen(codigo: str) -> bool:
    """¿Importa `EventoAlmacenado`?"""
    return any(
        isinstance(n, ast.ImportFrom) and any(a.name == "EventoAlmacenado" for a in n.names)
        for n in ast.walk(ast.parse(codigo))
    )


def _medir(contador) -> dict[str, int]:
    real: dict[str, int] = {}
    for ruta in sorted(SRC.rglob("*.py")):
        relativa = ruta.relative_to(RAIZ).as_posix()
        if _es_modulo_de_eventos(ruta) or relativa in PAYLOAD_QUE_NO_ES_DE_UN_EVENTO:
            continue
        cuenta = contador(ruta.read_text(encoding="utf-8"))
        if cuenta:
            real[relativa] = cuenta
    return real


class TestGuardaDeQuienArmaLosEventos:
    """`DM-01`: lo que se persiste se arma en el módulo de eventos, no en cada caso de uso."""

    def test_los_que_arman_eventos_son_los_declarados(self) -> None:
        assert _medir(contar_eventos_armados) == ARMAN_EVENTOS_PERSISTIDOS

    def test_detecta_un_evento_armado_a_mano(self) -> None:
        assert contar_eventos_armados("x = EventoParaAlmacenar(event_type='A', payload={})\n") == 1
        assert contar_eventos_armados("x = port.EventoParaAlmacenar('A', {})\n") == 1
        assert contar_eventos_armados("x = evento.a_almacenar()\n") == 0


class TestGuardaDeQuienLeeLosPayloads:
    """`DM-01`/`DM-03`: el formato persistido se lee en el módulo de eventos."""

    def test_las_lecturas_de_payload_son_las_declaradas(self) -> None:
        esperado = {**LEEN_PAYLOAD_EN_AGREGADOS, **LEEN_PAYLOAD_FUERA_DEL_DOMINIO}
        assert _medir(contar_lecturas_de_payload) == dict(sorted(esperado.items()))

    def test_detecta_las_dos_formas_de_leer(self) -> None:
        codigo = "a = payload['x']\nb = evento.payload.get('y')\nc = Modelo.payload['z'].astext\n"
        assert contar_lecturas_de_payload(codigo) == 3
        assert contar_lecturas_de_payload("a = datos['x']\nb = evento.payload\n") == 0

    def test_el_modulo_de_eventos_esta_permitido(self) -> None:
        assert _es_modulo_de_eventos(SRC / "actividad_evaluativa/entities/eventos_en_vivo.py")
        assert not _es_modulo_de_eventos(SRC / "actividad_evaluativa/entities/evaluacion.py")


class TestGuardaDeLosAgregadosYElAlmacen:
    """`DM-03`: un agregado se reconstruye desde eventos de dominio, no desde filas del almacén."""

    def test_los_agregados_que_conocen_el_almacen_son_los_declarados(self) -> None:
        real = [
            ruta.relative_to(RAIZ).as_posix()
            for ruta in sorted(SRC.glob("*/entities/*.py"))
            if not _es_modulo_de_eventos(ruta)
            and importa_el_registro_del_almacen(ruta.read_text(encoding="utf-8"))
        ]
        assert real == AGREGADOS_QUE_CONOCEN_EL_ALMACEN

    def test_detecta_el_import(self) -> None:
        assert importa_el_registro_del_almacen("from a.b import EventoAlmacenado\n")
        assert not importa_el_registro_del_almacen("from a.b import EventStorePort\n")


def test_cada_evento_persistido_lleva_la_version_de_su_esquema() -> None:
    """`ADR-002`: columna `schema_version` obligatoria, visible al leer el stream."""
    columna = EventoModel.__table__.columns.get("schema_version")
    assert columna is not None and not columna.nullable
    assert "schema_version" in EventoAlmacenado.__dataclass_fields__


class TestGuardaDeLosEventosYElReloj:
    """`US-12.3.2`: los eventos no conocen a los agregados y la hora de un hecho llega por parámetro."""

    def test_los_modulos_de_eventos_no_importan_agregados(self) -> None:
        agregados = (
            "actividad_evaluativa_periodo_abierto",
            "actividad_evaluativa_en_vivo",
            "conduccion_de_pregunta",
            "participacion_en_vivo",
            "entities.evaluacion",
        )
        infractores = [
            ruta.name
            for ruta in sorted((SRC / "actividad_evaluativa/entities").glob("eventos*.py"))
            for nodo in ast.walk(ast.parse(ruta.read_text(encoding="utf-8")))
            if isinstance(nodo, ast.ImportFrom) and (nodo.module or "").endswith(agregados)
        ]
        assert infractores == []

    def test_ni_las_entidades_ni_quien_emite_leen_el_reloj_del_sistema(self) -> None:
        base = SRC / "actividad_evaluativa"
        emisores = [
            ruta
            for ruta in sorted((base / "use_cases").glob("*.py"))
            if "reloj: Reloj" in ruta.read_text(encoding="utf-8")
        ]
        assert len(emisores) >= 18
        infractores = [
            ruta.name
            for ruta in [*sorted((base / "entities").rglob("*.py")), *emisores]
            if "datetime.now(" in ruta.read_text(encoding="utf-8")
        ]
        assert infractores == []
