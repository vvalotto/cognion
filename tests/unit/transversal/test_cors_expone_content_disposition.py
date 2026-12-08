"""CORS expone `Content-Disposition`: sin eso el frontend no lee el nombre del PDF de la constancia (`US-MF-03`)."""

import pytest
from fastapi.testclient import TestClient

from src.app import app
from src.settings import settings

pytestmark = pytest.mark.historia("US-MF-03")


def test_una_respuesta_entre_origenes_expone_content_disposition():
    origen = settings.cors_origins_list[0]

    respuesta = TestClient(app).get("/health", headers={"Origin": origen})

    assert "Content-Disposition" in respuesta.headers["access-control-expose-headers"]
