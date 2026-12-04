#!/usr/bin/env python3
"""Índice de los tests, siempre al día porque lee el código (`VT-04`).

Los tests viejos están en carpetas por incremento (`incN/`), que responden a «¿cuándo se escribió?» y no a
«¿qué protege?». Este script responde la segunda pregunta mirando qué importa cada archivo de test; no hay un
documento que se desactualice.

    python scripts/indice_de_tests.py evaluacion            tests que importan algo cuyo nombre contiene «evaluacion»
    python scripts/indice_de_tests.py --contexto identidad  tests que importan algo de `src/identidad/`
    python scripts/indice_de_tests.py --historia US-12.4.3  tests marcados con `historia("US-12.4.3")`
    python scripts/indice_de_tests.py --resumen             cuántos archivos de test hay por carpeta

Los tests nuevos van en `tests/<nivel>/<contexto>/<capa>/` (o `tests/<nivel>/transversal/`), no en `incN/`:
una guarda lo exige (`tests/unit/transversal/test_ubicacion_de_tests.py`).
"""

from __future__ import annotations

import argparse
import ast
from collections import Counter
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TESTS = RAIZ / "tests"
NIVELES = ("unit", "integration", "step_defs", "features", "uat")


def archivos_de_test() -> list[Path]:
    """Los archivos `test_*.py` y `*.feature`, ordenados."""
    return sorted(
        [*TESTS.rglob("test_*.py"), *TESTS.rglob("*.feature")],
        key=lambda ruta: ruta.as_posix(),
    )


def _arbol(ruta: Path) -> ast.Module | None:
    """El árbol de un archivo Python, o `None` si no se puede leer."""
    try:
        return ast.parse(ruta.read_text(encoding="utf-8"))
    except (SyntaxError, UnicodeDecodeError):
        return None


def importaciones(ruta: Path) -> set[str]:
    """Nombres completos que importa un archivo de `src` (`modulo` y `modulo.nombre`)."""
    arbol = _arbol(ruta) if ruta.suffix == ".py" else None
    encontrados: set[str] = set()
    for nodo in ast.walk(arbol) if arbol else []:
        if isinstance(nodo, ast.ImportFrom) and nodo.module and nodo.module.startswith("src"):
            encontrados.add(nodo.module)
            encontrados.update(f"{nodo.module}.{alias.name}" for alias in nodo.names)
        elif isinstance(nodo, ast.Import):
            encontrados.update(a.name for a in nodo.names if a.name.startswith("src"))
    return encontrados


def historias(ruta: Path) -> set[str]:
    """Historias declaradas con `pytest.mark.historia("US-...")` en un archivo de test."""
    arbol = _arbol(ruta) if ruta.suffix == ".py" else None
    ids: set[str] = set()
    for nodo in ast.walk(arbol) if arbol else []:
        if (
            isinstance(nodo, ast.Call)
            and isinstance(nodo.func, ast.Attribute)
            and nodo.func.attr == "historia"
        ):
            ids.update(
                a.value
                for a in nodo.args
                if isinstance(a, ast.Constant) and isinstance(a.value, str)
            )
    return ids


def por_texto(texto: str) -> list[Path]:
    """Devuelve los tests que importan algo de `src` cuyo nombre contiene `texto` (sin mayúsculas)."""
    buscado = texto.lower()
    return [r for r in archivos_de_test() if any(buscado in n.lower() for n in importaciones(r))]


def por_contexto(contexto: str) -> list[Path]:
    """Devuelve los tests que importan algo de `src/<contexto>/`."""
    prefijo = f"src.{contexto}"
    return [
        r
        for r in archivos_de_test()
        if any(n == prefijo or n.startswith(prefijo + ".") for n in importaciones(r))
    ]


def por_historia(historia: str) -> list[Path]:
    """Devuelve los tests marcados con `historia(<id>)`."""
    return [r for r in archivos_de_test() if historia in historias(r)]


def resumen() -> Counter[str]:
    """Cantidad de archivos de test por `<nivel>/<carpeta>`."""
    cuenta: Counter[str] = Counter()
    for ruta in archivos_de_test():
        partes = ruta.relative_to(TESTS).parts
        cuenta["/".join(partes[:2]) if len(partes) > 2 else partes[0]] += 1
    return cuenta


def main(argv: list[str] | None = None) -> int:
    """Punto de entrada; devuelve el código de salida."""
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument(
        "texto", nargs="?", help="parte del nombre de un módulo, clase o función de src"
    )
    parser.add_argument("--contexto", help="identidad, banco_preguntas, actividad_evaluativa, ...")
    parser.add_argument("--historia", help='id de historia, p. ej. "US-12.4.3"')
    parser.add_argument("--resumen", action="store_true", help="archivos de test por carpeta")
    args = parser.parse_args(argv)

    if args.resumen:
        for carpeta, n in sorted(resumen().items()):
            print(f"{n:4d}  tests/{carpeta}")
        return 0
    if args.contexto:
        encontrados = por_contexto(args.contexto)
    elif args.historia:
        encontrados = por_historia(args.historia)
    elif args.texto:
        encontrados = por_texto(args.texto)
    else:
        parser.print_help()
        return 2
    for ruta in encontrados:
        print(ruta.relative_to(RAIZ).as_posix())
    print(f"\n{len(encontrados)} archivos.")
    return 0 if encontrados else 1


if __name__ == "__main__":
    raise SystemExit(main())
