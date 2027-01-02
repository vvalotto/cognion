"""Las conexiones entre contextos que van al revés del orden (`US-12.4.3`, `ADR-033`)."""

from __future__ import annotations

import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from src.banco_preguntas.frameworks.conexiones import USO_DE_MATERIA
from src.composicion import conectar_contextos
from src.identidad.frameworks.conexiones import EVALUACIONES, MATERIAS, USO_EN_TRABAJOS
from src.notificaciones.frameworks.conexiones import COMISIONES
from src.shared.frameworks.conexiones import Conexion, ConexionNoRegistrada

RAIZ = Path(__file__).resolve().parents[3]
LAS_CONEXIONES = [
    ("materias", MATERIAS),
    ("evaluaciones", EVALUACIONES),
    ("comisiones", COMISIONES),
    ("uso en trabajos prácticos", USO_EN_TRABAJOS),
    ("uso de materias", USO_DE_MATERIA),
]


@pytest.fixture
def conexiones_vacias() -> Iterator[None]:
    """Quita las conexiones y las deja registradas al terminar, como en el resto de la suite."""
    for _, conexion in LAS_CONEXIONES:
        conexion.desregistrar()
    yield
    conectar_contextos()


class TestConexion:
    def test_usarla_sin_registrar_da_un_error_que_la_nombra(self):
        conexion: Conexion[str] = Conexion("lo que necesita X (`PuertoX`, de Y)")

        with pytest.raises(ConexionNoRegistrada, match="PuertoX"):
            conexion.obtener(None)  # type: ignore[arg-type]

    def test_el_error_indica_donde_se_registra(self):
        conexion: Conexion[str] = Conexion("algo")

        with pytest.raises(ConexionNoRegistrada, match=r"conectar_contextos\(\)"):
            conexion.obtener(None)  # type: ignore[arg-type]

    def test_devuelve_lo_que_arma_la_fabrica_con_la_sesion(self):
        conexion: Conexion[tuple[str, Any]] = Conexion("algo")
        conexion.registrar(lambda sesion: ("armado", sesion))
        sesion: Any = object()

        assert conexion.obtener(sesion) == ("armado", sesion)

    def test_registrar_otra_vez_reemplaza_a_la_anterior(self):
        conexion: Conexion[str] = Conexion("algo")
        conexion.registrar(lambda _: "primera")
        conexion.registrar(lambda _: "segunda")

        assert conexion.obtener(None) == "segunda"  # type: ignore[arg-type]


class TestLasConexiones:
    @pytest.mark.parametrize(
        ("nombre", "conexion"), LAS_CONEXIONES, ids=[n for n, _ in LAS_CONEXIONES]
    )
    def test_sin_registrar_fallan_con_un_error_que_las_nombra(
        self, conexiones_vacias, nombre, conexion
    ):
        with pytest.raises(ConexionNoRegistrada, match=nombre):
            conexion.obtener(None)

    @pytest.mark.parametrize(
        ("nombre", "conexion"), LAS_CONEXIONES, ids=[n for n, _ in LAS_CONEXIONES]
    )
    def test_conectar_contextos_las_registra(self, conexiones_vacias, nombre, conexion):
        conectar_contextos()

        assert conexion.obtener(None) is not None  # type: ignore[arg-type]

    def test_conectar_contextos_se_puede_llamar_mas_de_una_vez(self, conexiones_vacias):
        conectar_contextos()
        conectar_contextos()

        assert MATERIAS.obtener(None) is not None  # type: ignore[arg-type]


def test_la_aplicacion_las_registra_al_armarse():
    """Importar `src.app` en un proceso nuevo deja todas listas para usar, sin llamar a nada más."""
    codigo = (
        "import src.app\n"
        "from src.banco_preguntas.frameworks.conexiones import USO_DE_MATERIA\n"
        "from src.identidad.frameworks.conexiones import EVALUACIONES, MATERIAS, USO_EN_TRABAJOS\n"
        "from src.notificaciones.frameworks.conexiones import COMISIONES\n"
        "for c in (MATERIAS, EVALUACIONES, COMISIONES, USO_EN_TRABAJOS, USO_DE_MATERIA):\n"
        "    assert c.obtener(None) is not None\n"
        "print('conectadas')\n"
    )

    resultado = subprocess.run(
        [sys.executable, "-c", codigo], cwd=RAIZ, capture_output=True, text=True, check=False
    )

    assert resultado.returncode == 0, resultado.stderr[-800:]
    assert "conectadas" in resultado.stdout


def test_la_aplicacion_conecta_antes_de_incluir_los_routers():
    """`conectar_contextos()` va antes de `include_router` y del arranque del verificador."""
    fuente = (RAIZ / "src" / "app.py").read_text(encoding="utf-8")

    assert fuente.index("conectar_contextos()") < fuente.index("app.include_router(")
    assert fuente.index("conectar_contextos()") < fuente.index("lifespan=lifespan")
