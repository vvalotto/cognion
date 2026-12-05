"""La importación es todo o nada y respeta el orden del archivo (`US-MF-01`, `ADR-028`)."""

from __future__ import annotations

import asyncio

import pytest

from src.banco_preguntas.frameworks.repositories.pregunta_repository import (
    SQLAlchemyPreguntaRepository,
)
from tests.step_defs.banco_preguntas._importacion_api import (
    activas,
    crear_banco,
    enviar,
    limpiar,
)
from tests.step_defs.inc2._auth_headers import docente_asignado_a_materia
from tests.unit.banco_preguntas._importacion import archivo, verdadero_falso

pytestmark = pytest.mark.historia("US-MF-01")


@pytest.fixture(autouse=True)
def base_limpia():
    asyncio.run(limpiar())
    yield
    asyncio.run(limpiar())


def _preparar() -> tuple[str, dict[str, str]]:
    materia_id, banco_id = asyncio.run(crear_banco())
    _, headers = asyncio.run(docente_asignado_a_materia(materia_id))
    return banco_id, headers


def test_una_falla_a_mitad_de_la_importacion_no_deja_nada(monkeypatch) -> None:
    banco_id, headers = _preparar()
    guardar = SQLAlchemyPreguntaRepository.guardar
    llamadas = []

    async def falla_en_la_tercera(self, pregunta):
        llamadas.append(pregunta)
        if len(llamadas) == 3:
            raise RuntimeError("falla técnica")
        await guardar(self, pregunta)

    monkeypatch.setattr(SQLAlchemyPreguntaRepository, "guardar", falla_en_la_tercera)
    contenido = archivo(*[verdadero_falso(f"p{i}") for i in range(4)])

    respuesta = asyncio.run(enviar(banco_id, contenido, headers))

    assert respuesta.status_code == 500
    assert asyncio.run(activas(banco_id)) == []


def test_importa_200_preguntas_en_el_orden_del_archivo() -> None:
    banco_id, headers = _preparar()
    contenido = archivo(*[verdadero_falso(f"p{i:03d}") for i in range(200)])

    respuesta = asyncio.run(enviar(banco_id, contenido, headers))

    assert respuesta.status_code == 201
    assert [p.texto for p in asyncio.run(activas(banco_id))] == [f"p{i:03d}" for i in range(200)]
