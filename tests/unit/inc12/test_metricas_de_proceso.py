"""Las métricas del proceso se generan y cada ajuste declara su causa (`PR-01`, `PR-05`)."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[3]
_spec = importlib.util.spec_from_file_location(
    "metricas_de_proceso", RAIZ / "scripts" / "metricas_de_proceso.py"
)
assert _spec is not None and _spec.loader is not None
metricas = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(metricas)


def _tracker(raiz: Path, us_id: str, minutos: int, fases: tuple[int, ...], cerrado: bool) -> None:
    ruta = raiz / ".claude" / "tracking" / f"{us_id}-tracking.json"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(
        json.dumps(
            {
                "metadata": {"us_id": us_id, "us_title": us_id, "us_points": 3},
                "timeline": {
                    "started_at": "2026-01-01T10:00:00+00:00",
                    "completed_at": "2026-01-01T11:00:00+00:00" if cerrado else None,
                    "effective_seconds": minutos * 60,
                },
                "phases": [{"phase_number": n} for n in fases],
            }
        ),
        encoding="utf-8",
    )


def _repositorio(raiz: Path, filas: str) -> Path:
    for ruta in ("inc3/US-3.1.1.md", "inc3/US-3.1.2.md", "ajustes/US-ADJ-01.md"):
        destino = raiz / "docs" / "specs" / ruta
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text("# spec\n", encoding="utf-8")
    (raiz / "docs" / "specs" / "ajustes" / "ajustes-por-causa.csv").write_text(
        "id,incremento,iteracion,causa,motivo\n" + filas, encoding="utf-8"
    )
    return raiz


FILA = "US-ADJ-01,Inc3-ADJ,Inc3-ADJ-01,ux,pantalla\n"


class TestGeneracion:
    """El script, sobre un repositorio armado para la prueba."""

    def test_mide_los_trackers_cerrados_y_marca_los_parciales(self, tmp_path: Path) -> None:
        """Un tracker abierto no cuenta; al que le faltan fases, sí, marcado."""
        raiz = _repositorio(tmp_path, FILA)
        _tracker(raiz, "US-3.1.1", 10, (0, 2, 3, 7, 9), cerrado=True)
        _tracker(raiz, "US-ADJ-01", 30, (0, 3), cerrado=True)
        _tracker(raiz, "US-3.1.2", 99, (0,), cerrado=False)

        assert metricas.main(["--raiz", str(raiz)]) == 0

        carpeta = raiz / "quality" / "reports" / "metricas"
        datos = json.loads((carpeta / "implement-us-tiempos.json").read_text(encoding="utf-8"))
        assert datos["summary"]["n"] == 2
        assert datos["summary"]["median"] == 20.0
        assert datos["summary"]["parciales"] == 1
        assert {h["id"]: h["inc"] for h in datos["us"]} == {
            "US-3.1.1": "Inc3",
            "US-ADJ-01": "Inc3-ADJ",
        }
        assert datos["ajustes"] == [
            {
                "incremento": 3,
                "especificaciones": 3,
                "ajustes": 1,
                "defectos": 1,
                "especificacion": 0,
                "ux": 1,
                "integracion": 0,
                "regresion": 0,
                "mejora": 0,
            }
        ]
        assert "| 3 | 3 | 1 (33 %) |" in (carpeta / "implement-us-tiempos.md").read_text(
            encoding="utf-8"
        )

    def test_una_mejora_no_cuenta_como_defecto(self, tmp_path: Path) -> None:
        """Las mejoras son ajustes, pero no defectos."""
        raiz = _repositorio(tmp_path, "US-ADJ-01,Inc3-ADJ,Inc3-ADJ-01,mejora,pedido nuevo\n")

        filas = metricas.ajustes_por_incremento(raiz, metricas.leer_ajustes(raiz))

        assert (filas[0]["ajustes"], filas[0]["defectos"]) == (1, 0)

    @pytest.mark.parametrize(
        ("filas", "mensaje"),
        [
            ("", "US-ADJ-01: sin fila"),
            (FILA + "US-ADJ-02,Inc3,Inc3-1,ux,x\n", "US-ADJ-02: fila sin especificación"),
            ("US-ADJ-01,Inc3,Inc3-1,apuro,x\n", "causa desconocida 'apuro'"),
        ],
    )
    def test_rechaza_una_tabla_que_no_coincide(
        self, tmp_path: Path, filas: str, mensaje: str
    ) -> None:
        """Falta una fila, sobra una o la causa no existe."""
        raiz = _repositorio(tmp_path, filas)

        with pytest.raises(ValueError, match=mensaje):
            metricas.leer_ajustes(raiz)


class TestEsteRepositorio:
    """Los datos reales del proyecto."""

    def test_cada_especificacion_de_ajuste_declara_su_causa(self) -> None:
        """La guarda de `PR-01`: un ajuste nuevo sin causa hace fallar el CI."""
        assert metricas.leer_ajustes(RAIZ)

    def test_todos_los_trackers_se_pueden_ubicar(self) -> None:
        """Cada tracker tiene incremento y el informe se arma."""
        datos, texto = metricas.generar(RAIZ)

        assert json.loads(datos)["summary"]["n"] > 0
        assert "## Ajustes por causa" in texto
