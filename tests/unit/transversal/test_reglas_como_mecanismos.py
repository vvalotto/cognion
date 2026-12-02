"""Reglas que antes eran texto y hoy son mecanismos (`PR-04`)."""

from __future__ import annotations

import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[3]
ACTIVAR = RAIZ / "scripts" / "activar_hooks.sh"


def _git(carpeta: Path, *args: str) -> str:
    r = subprocess.run(
        ["git", *args], cwd=carpeta, capture_output=True, text=True, check=False, timeout=30
    )
    return r.stdout.strip()


def _clon(tmp_path: Path) -> Path:
    _git(tmp_path, "init", "--quiet")
    return tmp_path


def _activar(carpeta: Path) -> str:
    # Sin la configuración global del usuario, que podría fijar su propio core.hooksPath.
    entorno = {"PATH": "/usr/bin:/bin:/usr/local/bin", "GIT_CONFIG_GLOBAL": "/dev/null"}
    r = subprocess.run(
        [str(ACTIVAR)],
        cwd=carpeta,
        env=entorno,
        capture_output=True,
        text=True,
        check=True,
        timeout=30,
    )
    return r.stdout


class TestActivacionDeHooks:
    def test_activa_los_hooks_si_el_clon_no_tiene_ninguno(self, tmp_path: Path) -> None:
        clon = _clon(tmp_path)

        salida = _activar(clon)

        assert _git(clon, "config", "--local", "core.hooksPath") == ".githooks"
        assert "Activé" in salida

    def test_no_pisa_otra_ruta_y_avisa(self, tmp_path: Path) -> None:
        clon = _clon(tmp_path)
        _git(clon, "config", "core.hooksPath", "mis-hooks")

        salida = _activar(clon)

        assert _git(clon, "config", "--local", "core.hooksPath") == "mis-hooks"
        assert "AVISO" in salida

    def test_no_dice_nada_si_ya_estan_activos(self, tmp_path: Path) -> None:
        clon = _clon(tmp_path)
        _git(clon, "config", "core.hooksPath", str(clon / ".githooks"))

        assert _activar(clon) == ""

    def test_calidad_sh_los_activa(self) -> None:
        assert "scripts/activar_hooks.sh" in (RAIZ / "scripts" / "calidad.sh").read_text(
            encoding="utf-8"
        )


class TestPrettierExcluido:
    def test_el_frontend_queda_excluido_desde_la_raiz_y_desde_frontend(self) -> None:
        raiz = (RAIZ / ".prettierignore").read_text(encoding="utf-8").splitlines()
        frontend = (RAIZ / "frontend" / ".prettierignore").read_text(encoding="utf-8").splitlines()

        assert "frontend/" in raiz
        assert "*" in frontend
