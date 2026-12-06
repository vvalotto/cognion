"""La interfaz pública de Banco de Preguntas (`US-12.4.1`, `ADR-033`).

Requiere una base descartable (`DATABASE_URL` inline).
"""

from __future__ import annotations

import uuid
from collections.abc import AsyncIterator
from typing import Any

import pytest
from sqlalchemy import text

from src.banco_preguntas.entities.banco import Banco
from src.banco_preguntas.entities.dificultad import Dificultad
from src.banco_preguntas.entities.importancia import Importancia
from src.banco_preguntas.entities.materia import Materia
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.banco_preguntas.entities.opcion import Opcion
from src.banco_preguntas.entities.pregunta_plantilla import PreguntaPlantillaOpcionMultiple
from src.banco_preguntas.frameworks.repositories.banco_repository import SQLAlchemyBancoRepository
from src.banco_preguntas.frameworks.repositories.materia_repository import (
    SQLAlchemyMateriaRepository,
)
from src.banco_preguntas.frameworks.repositories.pregunta_repository import (
    SQLAlchemyPreguntaRepository,
)
from src.banco_preguntas.publico import (
    ContenidoPublicado,
    CorreccionPublicada,
    MateriaPublicada,
    MateriasDeBanco,
    NivelesPublicados,
    PreguntasDeBanco,
    RespuestaNoCorregible,
)
from src.shared.frameworks.db import SessionLocal


async def _vaciar() -> None:
    async with SessionLocal() as sesion:
        for tabla in ("pregunta_plantilla", "banco", "materia"):
            await sesion.execute(text(f"DELETE FROM {tabla}"))
        await sesion.commit()


@pytest.fixture
async def sembrado() -> AsyncIterator[tuple[Any, Materia, uuid.UUID]]:
    """Una materia con una pregunta de opción múltiple."""
    await _vaciar()
    async with SessionLocal() as sesion:
        materia = Materia.crear("Materia publicada")
        await SQLAlchemyMateriaRepository(sesion).guardar(materia)
        await sesion.commit()
        banco = Banco.crear(materia.id)
        await SQLAlchemyBancoRepository(sesion).guardar(banco)
        await sesion.commit()
        pregunta = PreguntaPlantillaOpcionMultiple.crear(
            banco.id,
            MetadatosPregunta("Enunciado", "U", "T", Dificultad.ALTO, Importancia.BAJO),
            [Opcion("A", False), Opcion("B", True)],
        )
        await SQLAlchemyPreguntaRepository(sesion).guardar(pregunta)
        await sesion.commit()
        yield sesion, materia, pregunta.id
    await _vaciar()


async def test_entrega_materias_con_tipos_propios(sembrado: tuple[Any, Materia, uuid.UUID]) -> None:
    """Obtener y listar."""
    sesion, materia, _ = sembrado
    materias = MateriasDeBanco(sesion)
    publicada = MateriaPublicada(materia.id, "Materia publicada")

    assert await materias.obtener(materia.id) == publicada
    assert await materias.listar() == [publicada]
    assert await materias.obtener(uuid.uuid4()) is None


async def test_entrega_contenido_detalle_niveles_y_correccion(
    sembrado: tuple[Any, Materia, uuid.UUID],
) -> None:
    """Cada consulta sobre una pregunta."""
    sesion, materia, pregunta_id = sembrado
    preguntas = PreguntasDeBanco(sesion)

    assert await preguntas.contar_activas(materia.id) == 1
    assert await preguntas.listar_ids_activas(materia.id) == [pregunta_id]
    assert await preguntas.contenido(pregunta_id) == ContenidoPublicado(
        "Enunciado", ["A", "B"], "opcion_multiple"
    )
    detalle = await preguntas.detalle_de_correccion(pregunta_id)
    assert detalle is not None
    assert (detalle.texto, detalle.contenido_correcto, detalle.opciones) == (
        "Enunciado",
        {"opcion_indice": 1},
        ["A", "B"],
    )
    assert detalle.como_texto is not None
    assert detalle.como_texto({"opcion_indice": 0}) == "A"
    assert await preguntas.niveles(pregunta_id) == NivelesPublicados("alto", "bajo")
    assert await preguntas.corregir(pregunta_id, {"opcion_indice": 1}) == CorreccionPublicada(
        True, "1"
    )


async def test_rechaza_una_forma_que_no_es_la_del_tipo(
    sembrado: tuple[Any, Materia, uuid.UUID],
) -> None:
    """Con el mensaje de la regla de respuesta."""
    sesion, _, pregunta_id = sembrado

    with pytest.raises(RespuestaNoCorregible, match="opcion_indice"):
        await PreguntasDeBanco(sesion).corregir(pregunta_id, {"valor": True})


async def test_lo_que_no_existe_es_none(sembrado: tuple[Any, Materia, uuid.UUID]) -> None:
    """Sin errores de otro contexto: decide el consumidor."""
    sesion, _, _ = sembrado
    preguntas, otra = PreguntasDeBanco(sesion), uuid.uuid4()

    assert await preguntas.contenido(otra) is None
    assert await preguntas.detalle_de_correccion(otra) is None
    assert await preguntas.niveles(otra) is None
    assert await preguntas.corregir(otra, {}) is None
    assert (await preguntas.contar_activas(otra), await preguntas.listar_ids_activas(otra)) == (
        0,
        [],
    )
