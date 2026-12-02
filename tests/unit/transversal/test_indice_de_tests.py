"""`scripts/indice_de_tests.py` responde qué tests cubren qué (`VT-04`)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

pytestmark = pytest.mark.historia("VT-04")

RAIZ = Path(__file__).resolve().parents[3]
_spec = importlib.util.spec_from_file_location(
    "indice_de_tests", RAIZ / "scripts" / "indice_de_tests.py"
)
assert _spec and _spec.loader
indice = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(indice)


@pytest.fixture
def arbol(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Un `tests/` chico: dos contextos, una historia marcada y un feature sin imports."""
    tests = tmp_path / "tests"
    (tests / "unit" / "inc1").mkdir(parents=True)
    (tests / "unit" / "identidad" / "entities").mkdir(parents=True)
    (tests / "features" / "inc1").mkdir(parents=True)
    (tests / "unit" / "inc1" / "test_evaluacion.py").write_text(
        "from src.actividad_evaluativa.entities.evaluacion import Evaluacion\n", encoding="utf-8"
    )
    (tests / "unit" / "identidad" / "entities" / "test_usuario.py").write_text(
        "import pytest\nimport src.identidad.entities.usuario\n"
        'pytestmark = pytest.mark.historia("US-9.9.9")\n',
        encoding="utf-8",
    )
    (tests / "features" / "inc1" / "alta.feature").write_text("Feature: alta\n", encoding="utf-8")
    (tests / "unit" / "inc1" / "test_roto.py").write_text("def (\n", encoding="utf-8")
    monkeypatch.setattr(indice, "RAIZ", tmp_path)
    monkeypatch.setattr(indice, "TESTS", tests)
    return tests


def _nombres(rutas: list[Path]) -> list[str]:
    return [r.name for r in rutas]


class TestConsultas:
    def test_por_texto_busca_en_el_nombre_de_lo_importado(self, arbol: Path) -> None:
        assert _nombres(indice.por_texto("Evaluacion")) == ["test_evaluacion.py"]

    def test_por_contexto_incluye_el_modulo_y_sus_nombres(self, arbol: Path) -> None:
        assert _nombres(indice.por_contexto("identidad")) == ["test_usuario.py"]
        assert indice.por_contexto("banco_preguntas") == []

    def test_por_historia_lee_el_marcador(self, arbol: Path) -> None:
        assert _nombres(indice.por_historia("US-9.9.9")) == ["test_usuario.py"]
        assert indice.por_historia("US-0.0.0") == []

    def test_un_archivo_que_no_se_puede_leer_no_rompe_el_indice(self, arbol: Path) -> None:
        assert "test_roto.py" in _nombres(indice.archivos_de_test())
        assert indice.importaciones(arbol / "unit" / "inc1" / "test_roto.py") == set()

    def test_el_resumen_cuenta_por_carpeta(self, arbol: Path) -> None:
        assert indice.resumen() == {
            "unit/inc1": 2,
            "unit/identidad": 1,
            "features/inc1": 1,
        }


class TestMain:
    def test_sin_argumentos_muestra_la_ayuda_y_sale_con_dos(self, arbol: Path, capsys) -> None:
        assert indice.main([]) == 2
        assert "VT-04" in capsys.readouterr().out

    def test_con_resultados_sale_con_cero_y_los_lista(self, arbol: Path, capsys) -> None:
        assert indice.main(["--contexto", "identidad"]) == 0
        salida = capsys.readouterr().out
        assert "tests/unit/identidad/entities/test_usuario.py" in salida
        assert "1 archivos." in salida

    def test_sin_resultados_sale_con_uno(self, arbol: Path) -> None:
        assert indice.main(["--historia", "US-0.0.0"]) == 1

    def test_resumen_sale_con_cero(self, arbol: Path, capsys) -> None:
        assert indice.main(["--resumen"]) == 0
        assert "tests/unit/inc1" in capsys.readouterr().out


def test_el_script_funciona_sobre_los_tests_reales() -> None:
    """Con el repositorio real encuentra tests de un agregado conocido."""
    real = importlib.util.module_from_spec(_spec)  # type: ignore[arg-type]
    _spec.loader.exec_module(real)  # type: ignore[union-attr]

    assert real.por_texto("actividad_evaluativa_en_vivo")
