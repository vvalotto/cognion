"""La cabecera `Content-Security-Policy` del servidor de despliegue (`FE-04`, `ADR-013`)."""

from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src.app import app as app_de_desarrollo
from src.servidor import POLITICA_DE_CONTENIDO, crear_servidor

pytestmark = pytest.mark.historia("FE-04")


@pytest.fixture
def cliente(tmp_path: Path) -> TestClient:
    """El servidor de despliegue sobre un build mínimo."""
    (tmp_path / "assets").mkdir()
    (tmp_path / "index.html").write_text("<!doctype html><title>Cognion</title>", encoding="utf-8")
    (tmp_path / "assets" / "app.js").write_text("export {}", encoding="utf-8")
    return TestClient(crear_servidor(tmp_path))


@pytest.mark.parametrize(
    "ruta", ["/", "/login", "/assets/app.js", "/assets/falta.js", "/api/health", "/api/no-existe"]
)
def test_todas_las_respuestas_http_llevan_la_politica(cliente: TestClient, ruta: str) -> None:
    """Página, archivos, 404 y API llevan la misma cabecera."""
    assert cliente.get(ruta).headers["content-security-policy"] == POLITICA_DE_CONTENIDO


def test_la_politica_no_admite_codigo_ajeno_ni_en_linea() -> None:
    """Solo el propio origen, sin comodines ni excepciones `unsafe`."""
    directivas = dict(d.split(" ", 1) for d in POLITICA_DE_CONTENIDO.split("; "))

    assert directivas["default-src"] == "'self'"
    assert directivas["script-src"] == "'self'"
    assert directivas["connect-src"] == "'self'"
    assert directivas["object-src"] == "'none'"
    assert directivas["frame-ancestors"] == "'none'"
    assert "unsafe" not in POLITICA_DE_CONTENIDO
    assert "*" not in POLITICA_DE_CONTENIDO and "http" not in POLITICA_DE_CONTENIDO


def test_la_pagina_del_build_no_necesita_codigo_en_linea() -> None:
    """Un `<script>` o `<style>` escrito en `index.html` quedaría bloqueado por la política."""
    html = (Path(__file__).resolve().parents[3] / "frontend" / "index.html").read_text(
        encoding="utf-8"
    )

    assert "<style" not in html
    assert all("src=" in trozo.split(">")[0] for trozo in html.split("<script")[1:])


@pytest.mark.historia("US-ADJ-70")
@pytest.mark.parametrize(
    "ruta", ["/api/docs", "/api/docs/", "/api/redoc", "/api/docs/oauth2-redirect"]
)
def test_el_servidor_no_publica_la_documentacion_interactiva(tmp_path: Path, ruta: str) -> None:
    """La documentación carga código de un CDN que la política bloquea (`RI-06`)."""
    cliente = TestClient(crear_servidor(tmp_path))

    assert cliente.get(ruta).status_code == 404


@pytest.mark.historia("US-ADJ-70")
def test_la_documentacion_sigue_en_desarrollo() -> None:
    """`src.app`, la aplicación sin el servidor de despliegue, no cambia."""
    assert TestClient(app_de_desarrollo).get("/docs").status_code == 200
