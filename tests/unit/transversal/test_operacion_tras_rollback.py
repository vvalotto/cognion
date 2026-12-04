"""Después de un `rollback`, la base conoce una migración que la imagen vieja no trae (`deploy/`)."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.unit.inc10._servidor import correr, log, preparar

AVISO = "la base tiene migraciones más nuevas"


@pytest.mark.parametrize("subcomando", ["iniciar", "migrar"])
def test_con_una_base_mas_nueva_que_la_imagen_se_sigue_sin_migrar(
    tmp_path: Path, subcomando: str
) -> None:
    carpeta = preparar(tmp_path, base_mas_nueva=True)

    r = correr(tmp_path, carpeta, "cognion.sh", subcomando)

    assert r.returncode == 0, r.stderr
    assert AVISO in r.stderr
    if subcomando == "iniciar":
        assert any(linea.startswith("UP_APP") for linea in log(tmp_path))
        assert "Servicios arriba" in r.stdout


def test_desplegar_una_version_anterior_a_la_base_tambien_sigue(tmp_path: Path) -> None:
    carpeta = preparar(tmp_path, base_mas_nueva=True)

    r = correr(tmp_path, carpeta, "cognion.sh", "desplegar", "cognion:anterior")

    assert r.returncode == 0, r.stderr
    assert AVISO in r.stderr


@pytest.mark.parametrize("subcomando", ["iniciar", "migrar"])
def test_otra_falla_de_migracion_sigue_cortando(tmp_path: Path, subcomando: str) -> None:
    carpeta = preparar(tmp_path, migracion_falla=True)

    r = correr(tmp_path, carpeta, "cognion.sh", subcomando)

    assert r.returncode != 0
    assert "La migración falló" in r.stderr
    assert not any(linea.startswith("UP_APP") for linea in log(tmp_path))
