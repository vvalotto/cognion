"""Métricas de diseño (`scripts/metricas_de_diseno.py`) sobre un proyecto mínimo de valores conocidos."""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest

RAIZ = Path(__file__).resolve().parents[3]
SCRIPT = RAIZ / "scripts" / "metricas_de_diseno.py"
_spec = importlib.util.spec_from_file_location("metricas_de_diseno", SCRIPT)
assert _spec is not None and _spec.loader is not None
metricas = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(metricas)

# `ventas` depende de `stock` y su dominio importa hacia afuera (una violación de capas).
FUENTES = {
    "src/__init__.py": "",
    "src/app.py": "from src.ventas.frameworks import api\n",
    "src/settings.py": "import sqlalchemy\n\nVALOR = 1\n",
    "src/stock/__init__.py": "",
    "src/stock/entities/__init__.py": "",
    "src/stock/entities/ports/__init__.py": "",
    "src/stock/entities/ports/repo.py": (
        "from abc import ABC, abstractmethod\n\n\nclass Repo(ABC):\n"
        "    @abstractmethod\n    def leer(self) -> int: ...\n"
    ),
    "src/stock/entities/articulo.py": "class Articulo:\n    pass\n",
    "src/ventas/__init__.py": "",
    "src/ventas/entities/__init__.py": "",
    "src/ventas/entities/venta.py": (
        "import json\n\nimport sqlalchemy\n\nfrom src.ventas.use_cases import vender\n"
    ),
    "src/ventas/use_cases/__init__.py": "",
    "src/ventas/use_cases/vender.py": (
        "class VenderUseCase:\n"
        "    def execute(self, n: int) -> int:\n"
        "        if n > 1:\n            return 1\n        return 0\n"
    ),
    "src/ventas/frameworks/__init__.py": "",
    "src/ventas/frameworks/api.py": (
        "from src.settings import VALOR\nfrom src.stock.entities.ports.repo import Repo\n\n\n"
        "class RepoSql(Repo):\n    pass\n\n\nclass RepoCache(RepoSql):\n    pass\n"
    ),
    "tests/test_nada.py": "def test_nada():\n    assert True\n",
}


def _correr(proyecto: Path, *argumentos: str) -> subprocess.CompletedProcess[str]:
    """Corre el script aparte: `grimp` no puede leer otro `src` si este proceso ya importó el real."""
    return subprocess.run(
        [sys.executable, str(SCRIPT), *argumentos, "--raiz", str(proyecto)],
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.fixture(scope="module")
def proyecto(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """El proyecto mínimo, ya medido como `BL-001`."""
    raiz = tmp_path_factory.mktemp("proyecto")
    for ruta, texto in FUENTES.items():
        (raiz / ruta).parent.mkdir(parents=True, exist_ok=True)
        (raiz / ruta).write_text(texto, encoding="utf-8")
    (raiz / "pyproject.toml").write_text(
        "[tool.codeguard]\nmax_cyclomatic_complexity = 10\n"
        "[tool.designreviewer]\nmax_wmc = 25\nmax_cbo = 12\n",
        encoding="utf-8",
    )
    corrida = _correr(raiz, "BL-001", "--codigo", str(raiz))
    assert corrida.returncode == 0, corrida.stderr
    return raiz


@pytest.fixture(scope="module")
def medido(proyecto: Path) -> dict[str, Any]:
    """La instantánea del proyecto mínimo."""
    ruta = proyecto / "quality/reports/metricas/diseno/BL-001.json"
    return json.loads(ruta.read_text(encoding="utf-8"))


class TestMedicion:
    def test_acoplamiento_e_inestabilidad_salen_de_los_imports(self, medido) -> None:
        paquetes = medido["acoplamiento"]["paquetes"]

        # 1 de 2 clases es abstracta, nadie sale y `ventas.frameworks` entra: D' = |0,5 + 0 - 1|.
        assert paquetes["stock.entities"] == {"ca": 1, "ce": 0, "i": 0.0, "a": 0.5, "d": 0.5}
        assert paquetes["ventas.frameworks"] == {"ca": 1, "ce": 2, "i": 0.67, "a": 0.0, "d": 0.33}

    def test_app_y_settings_no_forman_un_ciclo(self, medido) -> None:
        assert medido["acoplamiento"]["ciclos"]["paquetes"] == []

    def test_informa_la_violacion_de_capas(self, medido) -> None:
        arquitectura = medido["arquitectura"]

        assert arquitectura["violaciones_de_capas"] == [
            "src.ventas.entities.venta -> src.ventas.use_cases.vender"
        ]

    def test_el_dominio_impuro_es_el_que_usa_terceros_no_la_biblioteca_estandar(
        self, medido
    ) -> None:
        assert medido["arquitectura"]["dominio_con_terceros"] == ["src.ventas.entities.venta"]

    def test_cuenta_las_piezas(self, medido) -> None:
        arquitectura = medido["arquitectura"]

        assert (arquitectura["casos_de_uso"], arquitectura["entidades"]) == (1, 1)
        assert arquitectura["puertos"] == 1

    def test_dit_sigue_la_herencia_entre_modulos(self, medido) -> None:
        # RepoCache -> RepoSql -> Repo -> ABC (ajena a `src/`, un nivel).
        assert medido["clases"]["dit"]["max"] == 4

    def test_complejidad(self, medido) -> None:
        assert medido["complejidad"]["max"] == 2
        assert medido["complejidad"]["rangos"] == {"A": 2}


class TestFunciones:
    def test_ciclos(self) -> None:
        grafo = {"a": {"b"}, "b": {"a"}, "c": {"a"}, "d": set()}

        assert metricas.ciclos(grafo) == [["a", "b"]]

    def test_distribucion(self) -> None:
        assert metricas.distribucion(list(range(1, 11))) == {"max": 10, "mediana": 5.5, "p90": 9}

    def test_la_cobertura_de_otro_codigo_se_omite(self, tmp_path: Path, capsys) -> None:
        datos = {"meta": {"timestamp": "2026-12-25"}, "files": {}}
        (tmp_path / "coverage.json").write_text(json.dumps(datos), encoding="utf-8")

        assert metricas.leer_cobertura(tmp_path, {"src.app": ""}) is None
        assert "no corresponde" in capsys.readouterr().err


class TestPagina:
    def _datos(self, texto: str) -> dict[str, Any]:
        inicio = texto.index('id="datos">') + len('id="datos">')
        return json.loads(texto[inicio : texto.index("</script>", inicio)])

    def test_lleva_los_datos_de_la_instantanea(self, proyecto: Path, medido) -> None:
        texto = (proyecto / "quality/reports/metricas/diseno.html").read_text(encoding="utf-8")

        assert self._datos(texto)["instantaneas"] == {"BL-001": medido}

    def test_un_dato_no_puede_cerrar_el_script(self) -> None:
        texto = metricas.pagina({"BL-001": {"x": "</script><b>"}}, {}, {})

        assert self._datos(texto)["instantaneas"]["BL-001"]["x"] == "</script><b>"

    def test_se_abre_sin_conexion(self) -> None:
        plantilla = metricas.PLANTILLA.read_text(encoding="utf-8")

        assert "https://" not in plantilla
        assert " src=" not in plantilla
        assert "@import" not in plantilla


class TestInforme:
    def test_sin_baseline_rearma_el_mismo_informe(self, proyecto: Path) -> None:
        informe = proyecto / "quality/reports/metricas/diseno.md"
        antes = informe.read_text(encoding="utf-8")

        assert _correr(proyecto).returncode == 0
        assert informe.read_text(encoding="utf-8") == antes

    def test_rechaza_una_baseline_mal_escrita(self, proyecto: Path) -> None:
        assert _correr(proyecto, "24").returncode == 2

    def test_el_informe_versionado_esta_al_dia_con_sus_instantaneas(self) -> None:
        carpeta = RAIZ / metricas.CARPETA
        instantaneas = {
            r.stem: json.loads(r.read_text(encoding="utf-8"))
            for r in sorted((carpeta / "diseno").glob("BL-*.json"))
        }

        datos = (instantaneas, metricas.leer_advertencias(RAIZ), metricas.leer_umbrales(RAIZ))

        assert (carpeta / "diseno.md").read_text(encoding="utf-8") == metricas.informe(*datos)
        assert (carpeta / "diseno.html").read_text(encoding="utf-8") == metricas.pagina(*datos)
