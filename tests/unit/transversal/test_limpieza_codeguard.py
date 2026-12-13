"""Guarda de la limpieza de hallazgos menores de CodeGuard (`US-RT-11`).

Falla si vuelve el código sin uso, una línea de más de 100 caracteres en `src/`, una de las dos
funciones complejas por encima de 10 o la función repetida de Analytics.
"""

from __future__ import annotations

import ast
import tomllib
from pathlib import Path

from radon.complexity import cc_visit

RAIZ = Path(__file__).resolve().parents[3]
SRC = RAIZ / "src"
LIMITE_LINEA = 100
LIMITE_COMPLEJIDAD = 10

SIN_USO = (
    "get_canal_envio_port",
    "get_estudiante_consulta_port",
    "get_pregunta_metadato_consulta_port",
    "get_event_store",
    "ObtenerMateriaUseCase",
)
# `get_comision_consulta_port` sigue en Identidad y Banco; solo se borró de estos tres.
SIN_USO_POR_ARCHIVO = {
    "src/notificaciones/frameworks/dependencies.py": ("get_comision_consulta_port",),
    "src/analytics/frameworks/dependencies.py": ("get_comision_consulta_port",),
    "src/actividad_evaluativa/frameworks/dependencies.py": ("get_comision_consulta_port",),
}


def _archivos_de_src() -> list[Path]:
    return [p for p in SRC.rglob("*.py") if "__pycache__" not in p.parts]


def test_no_queda_codigo_sin_uso() -> None:
    """Ningún archivo de `src/` define ni llama lo que se borró."""
    encontrados = [
        f"{p.relative_to(RAIZ)}: {nombre}"
        for p in _archivos_de_src()
        for nombre in SIN_USO
        if nombre in p.read_text(encoding="utf-8")
    ]
    assert encontrados == []
    assert not (SRC / "notificaciones" / "frameworks" / "dependencies.py").exists()
    for ruta, nombres in SIN_USO_POR_ARCHIVO.items():
        archivo = RAIZ / ruta
        if archivo.exists():
            assert not any(n in archivo.read_text(encoding="utf-8") for n in nombres), ruta


def _import_no_divisible(linea: str) -> bool:
    """Lo que no se puede partir lleva `# noqa: E501`: un import de ruta larga o la descripción de la API."""
    es_import = linea.startswith("from ") and linea.endswith("import (  # noqa: E501")
    es_descripcion_de_la_api = linea.lstrip().startswith('"""') and linea.endswith("  # noqa: E501")
    return es_import or es_descripcion_de_la_api


def test_ninguna_linea_de_src_supera_los_100_caracteres() -> None:
    """`E501` ya no es una excepción: nada en `src/` pasa del límite."""
    largas = [
        f"{p.relative_to(RAIZ)}:{n}"
        for p in _archivos_de_src()
        for n, linea in enumerate(p.read_text(encoding="utf-8").splitlines(), start=1)
        if len(linea) > LIMITE_LINEA and not _import_no_divisible(linea)
    ]
    assert largas == []


def test_ruff_vigila_la_longitud_de_linea_en_src() -> None:
    """`E501` está seleccionada, no ignorada, y solo se exceptúan los tests y los scripts."""
    config = tomllib.loads((RAIZ / "pyproject.toml").read_text(encoding="utf-8"))["tool"]["ruff"]
    lint = config["lint"]
    assert "E" in lint["select"]
    assert "E501" not in lint.get("ignore", [])
    excepciones = lint["per-file-ignores"]
    assert "E501" in excepciones.get("tests/**", [])
    assert not any("E501" in v for k, v in excepciones.items() if k.startswith("src"))


def _complejidad(ruta: str, nombre: str) -> int:
    codigo = (RAIZ / ruta).read_text(encoding="utf-8")
    mayor = 0
    for bloque in cc_visit(codigo):
        metodos = getattr(bloque, "methods", None)
        for item in [bloque, *(metodos or [])]:
            if item.name == nombre:
                mayor = max(mayor, item.complexity)
    return mayor


def test_las_dos_funciones_complejas_bajan_a_10_o_menos() -> None:
    """`_validar_entorno_estricto` y `listar` de cuentas ya no superan la complejidad 10."""
    assert 0 < _complejidad("src/settings.py", "_validar_entorno_estricto") <= LIMITE_COMPLEJIDAD
    cuentas = "src/identidad/frameworks/repositories/cuenta_query_repository.py"
    assert 0 < _complejidad(cuentas, "listar") <= LIMITE_COMPLEJIDAD


def test_a_evento_almacenado_esta_una_sola_vez_en_analytics() -> None:
    """Los dos adaptadores de desempeño comparten la función en lugar de copiarla."""
    definiciones = []
    for p in (SRC / "analytics").rglob("*.py"):
        arbol = ast.parse(p.read_text(encoding="utf-8"))
        definiciones += [
            str(p.relative_to(RAIZ))
            for n in ast.walk(arbol)
            if isinstance(n, ast.FunctionDef)
            and n.name in ("_a_evento_almacenado", "a_evento_almacenado")
        ]
    assert len(definiciones) == 1, definiciones
