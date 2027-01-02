"""Trinquete de las advertencias de DesignReviewer (`IQ-02`)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from typing import Any

import pytest

RAIZ = Path(__file__).resolve().parents[3]
_spec = importlib.util.spec_from_file_location(
    "trinquete_designreviewer", RAIZ / "scripts" / "trinquete_designreviewer.py"
)
assert _spec and _spec.loader
trinquete = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(trinquete)


def _informe(advertencias: dict[str, int], bloqueantes: int = 0) -> dict[str, Any]:
    resultados = [
        {"analyzer": tipo, "severity": "warning"}
        for tipo, n in advertencias.items()
        for _ in range(n)
    ]
    return {"summary": {"blocking_issues": bloqueantes}, "results": resultados}


def _limite(total: int, por_tipo: dict[str, int]) -> dict[str, Any]:
    return {"total": total, "por_analizador": por_tipo}


class TestContar:
    def test_cuenta_el_total_y_cada_tipo(self) -> None:
        actual = trinquete.contar(_informe({"LCOMAnalyzer": 2, "FanOutAnalyzer": 1}))

        assert actual == {
            "bloqueantes": 0,
            "total": 3,
            "por_analizador": {"FanOutAnalyzer": 1, "LCOMAnalyzer": 2},
        }

    def test_solo_cuenta_advertencias(self) -> None:
        informe = _informe({"LCOMAnalyzer": 1})
        informe["results"].append({"analyzer": "CBOAnalyzer", "severity": "critical"})

        assert trinquete.contar(informe)["total"] == 1


class TestComparar:
    def test_igual_al_tope_pasa(self) -> None:
        actual = trinquete.contar(_informe({"LCOMAnalyzer": 2}))

        assert trinquete.comparar(actual, _limite(2, {"LCOMAnalyzer": 2})) == []

    def test_mejor_que_el_tope_pasa(self) -> None:
        actual = trinquete.contar(_informe({"LCOMAnalyzer": 1}))

        assert trinquete.comparar(actual, _limite(2, {"LCOMAnalyzer": 2})) == []

    def test_subir_el_total_falla(self) -> None:
        actual = trinquete.contar(_informe({"LCOMAnalyzer": 3}))

        problemas = trinquete.comparar(actual, _limite(2, {"LCOMAnalyzer": 3}))

        assert any("Advertencias: 3 (tope 2)" in p for p in problemas)

    def test_un_tipo_que_sube_falla_aunque_el_total_baje(self) -> None:
        """Arreglar un método largo no compensa un Demeter nuevo."""
        actual = trinquete.contar(_informe({"LCOMAnalyzer": 2}))

        problemas = trinquete.comparar(
            actual, _limite(5, {"LCOMAnalyzer": 1, "LongMethodAnalyzer": 4})
        )

        assert problemas == ["LCOMAnalyzer: 2 (tope 1)."]

    def test_un_tipo_nuevo_tiene_tope_cero(self) -> None:
        actual = trinquete.contar(_informe({"DataClumpsAnalyzer": 1}))

        assert trinquete.comparar(actual, _limite(9, {})) == ["DataClumpsAnalyzer: 1 (tope 0)."]

    def test_un_bloqueante_falla(self) -> None:
        actual = trinquete.contar(_informe({}, bloqueantes=1))

        assert trinquete.comparar(actual, _limite(0, {})) == ["1 violaciones CRITICAL (bloquean)."]


class TestBajar:
    def test_baja_lo_que_mejoro(self) -> None:
        actual = trinquete.contar(_informe({"LCOMAnalyzer": 1}))

        nuevo = trinquete.bajar(actual, _limite(5, {"LCOMAnalyzer": 3, "LongMethodAnalyzer": 2}))

        assert nuevo["total"] == 1
        assert nuevo["por_analizador"] == {"LCOMAnalyzer": 1, "LongMethodAnalyzer": 0}

    def test_nunca_sube_el_tope(self) -> None:
        actual = trinquete.contar(_informe({"LCOMAnalyzer": 9}))

        nuevo = trinquete.bajar(actual, _limite(2, {"LCOMAnalyzer": 2}))

        assert nuevo["total"] == 2
        assert nuevo["por_analizador"] == {"LCOMAnalyzer": 2}

    def test_conserva_el_resto_del_archivo(self) -> None:
        nuevo = trinquete.bajar(trinquete.contar(_informe({})), {**_limite(1, {}), "nota": "x"})

        assert nuevo["nota"] == "x"


class TestMain:
    def test_con_un_informe_que_cumple_sale_con_cero(self, tmp_path: Path, capsys) -> None:
        informe = tmp_path / "informe.json"
        limite = json.loads(trinquete.LIMITE.read_text(encoding="utf-8"))
        informe.write_text(
            json.dumps(_informe({t: n for t, n in limite["por_analizador"].items()})),
            encoding="utf-8",
        )

        assert trinquete.main(["--informe", str(informe)]) == 0
        assert "advertencias" in capsys.readouterr().out

    def test_con_una_advertencia_de_mas_sale_con_uno(self, tmp_path: Path) -> None:
        informe = tmp_path / "informe.json"
        limite = json.loads(trinquete.LIMITE.read_text(encoding="utf-8"))
        de_mas = {t: n for t, n in limite["por_analizador"].items()}
        de_mas["LCOMAnalyzer"] += 1
        informe.write_text(json.dumps(_informe(de_mas)), encoding="utf-8")

        assert trinquete.main(["--informe", str(informe)]) == 1

    def test_bajar_reescribe_el_tope_solo_hacia_abajo(self, tmp_path: Path, monkeypatch) -> None:
        archivo = tmp_path / "limite.json"
        archivo.write_text(json.dumps(_limite(3, {"LCOMAnalyzer": 3})), encoding="utf-8")
        monkeypatch.setattr(trinquete, "LIMITE", archivo)
        informe = tmp_path / "informe.json"
        informe.write_text(json.dumps(_informe({"LCOMAnalyzer": 1})), encoding="utf-8")

        assert trinquete.main(["--informe", str(informe), "--bajar"]) == 0
        assert json.loads(archivo.read_text(encoding="utf-8")) == _limite(1, {"LCOMAnalyzer": 1})


class TestLimiteVersionado:
    def test_el_total_es_la_suma_de_los_tipos(self) -> None:
        limite = json.loads(trinquete.LIMITE.read_text(encoding="utf-8"))

        assert limite["total"] == sum(limite["por_analizador"].values())

    @pytest.mark.parametrize("clave", ["nota", "fijado", "total", "por_analizador"])
    def test_tiene_las_claves_esperadas(self, clave: str) -> None:
        assert clave in json.loads(trinquete.LIMITE.read_text(encoding="utf-8"))

    def test_el_umbral_de_metodo_largo_y_demeter_estan_en_pyproject(self) -> None:
        texto = (RAIZ / "pyproject.toml").read_text(encoding="utf-8")

        assert "max_method_lines = 40" in texto
        assert "max_demeter_depth = 2" in texto


class TestInstrumentosDelCierre:
    """El cierre de Incremento corre ArchitectAnalyst (decisión del 2026-12-16, reemplaza a `IQ-03`)."""

    def test_el_workflow_manda_correr_architectanalyst_con_la_configuracion(self) -> None:
        texto = (RAIZ / "docs" / "plans" / "WORKFLOW-DESARROLLO.md").read_text(encoding="utf-8")

        assert "architectanalyst src --config pyproject.toml" in texto

    def test_el_pre_push_y_el_ci_corren_el_trinquete(self) -> None:
        hook = (RAIZ / ".githooks" / "pre-push").read_text(encoding="utf-8")
        ci = (RAIZ / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")

        assert "scripts/trinquete_designreviewer.py" in hook
        assert "scripts/trinquete_designreviewer.py" in ci
