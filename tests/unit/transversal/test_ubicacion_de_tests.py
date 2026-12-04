"""Los tests nuevos no van en las carpetas por incremento (`VT-04`).

Las carpetas `incN/` y `sp-adj*/` responden a «¿cuándo se escribió?». Los archivos que ya estaban se
congelaron en `tests/ubicacion_legada.txt`; un archivo nuevo ahí falla este test. Los tests nuevos van en
`tests/<nivel>/<contexto>/<capa>/` o, si cruzan contextos (guardas, scripts, documentación), en
`tests/<nivel>/transversal/`. La lista solo se achica.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

pytestmark = pytest.mark.historia("VT-04")

TESTS = Path(__file__).resolve().parents[2]
NIVELES = ("unit", "integration", "step_defs", "features", "uat")
CARPETA_POR_INCREMENTO = re.compile(r"(inc\d|sp[-_]adj)")
LEGADO = TESTS / "ubicacion_legada.txt"


def _archivos_en_carpetas_por_incremento() -> set[str]:
    """Todos los archivos que hoy hay en `tests/<nivel>/incN/` y `sp-adj*/`."""
    encontrados: set[str] = set()
    for nivel in NIVELES:
        for carpeta in sorted((TESTS / nivel).iterdir()):
            if carpeta.is_dir() and CARPETA_POR_INCREMENTO.match(carpeta.name):
                encontrados.update(
                    f"tests/{ruta.relative_to(TESTS).as_posix()}"
                    for ruta in carpeta.rglob("*")
                    if ruta.is_file() and "__pycache__" not in ruta.parts and ruta.suffix != ".pyc"
                )
    return encontrados


def _legado() -> set[str]:
    return {
        linea.strip()
        for linea in LEGADO.read_text(encoding="utf-8").splitlines()
        if linea.strip() and not linea.startswith("#")
    }


def test_no_hay_archivos_nuevos_en_las_carpetas_por_incremento() -> None:
    nuevos = sorted(_archivos_en_carpetas_por_incremento() - _legado())

    assert nuevos == [], (
        "Estos archivos están en una carpeta por incremento; ubicalos en "
        f"tests/<nivel>/<contexto>/<capa>/ o tests/<nivel>/transversal/: {nuevos}"
    )


def test_la_lista_congelada_no_tiene_duplicados() -> None:
    lineas = [
        linea.strip()
        for linea in LEGADO.read_text(encoding="utf-8").splitlines()
        if linea.strip() and not linea.startswith("#")
    ]

    assert len(lineas) == len(set(lineas))


def test_la_guarda_detecta_un_archivo_nuevo(tmp_path: Path) -> None:
    """Sembrar un archivo en una carpeta por incremento lo hace aparecer como nuevo."""
    sembrado = TESTS / "unit" / "inc12" / "_sembrado_por_el_test.py"
    sembrado.write_text("", encoding="utf-8")
    try:
        nuevos = _archivos_en_carpetas_por_incremento() - _legado()
    finally:
        sembrado.unlink()

    assert nuevos == {"tests/unit/inc12/_sembrado_por_el_test.py"}
