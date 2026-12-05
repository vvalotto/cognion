"""Apoyo para los tests de la importación contra la API y la base (`US-MF-01`)."""

from __future__ import annotations

import uuid
from typing import Any

from httpx import ASGITransport, AsyncClient, Response
from sqlalchemy import text

from src.app import app
from src.banco_preguntas.entities.banco import Banco
from src.banco_preguntas.entities.materia import Materia
from src.banco_preguntas.frameworks.repositories.banco_repository import SQLAlchemyBancoRepository
from src.banco_preguntas.frameworks.repositories.materia_repository import (
    SQLAlchemyMateriaRepository,
)
from src.banco_preguntas.frameworks.repositories.pregunta_repository import (
    SQLAlchemyPreguntaRepository,
)
from src.shared.frameworks.db import unidad_de_trabajo

_TABLAS = (
    "pregunta_plantilla",
    "comision_docentes",
    "comision",
    "docente",
    "administrador",
    "usuario",
    "banco",
    "materia",
)


async def limpiar() -> None:
    """Vacía las tablas que usan estos tests."""
    async with unidad_de_trabajo() as session:
        for tabla in _TABLAS:
            await session.execute(text(f"DELETE FROM {tabla}"))


async def crear_banco() -> tuple[str, str]:
    """Crea una materia con su banco y devuelve `(materia_id, banco_id)`."""
    async with unidad_de_trabajo() as session:
        materia = Materia.crear(f"Materia {uuid.uuid4()}")
        await SQLAlchemyMateriaRepository(session).guardar(materia)
        banco = Banco.crear(materia.id)
        await SQLAlchemyBancoRepository(session).guardar(banco)
    return str(materia.id), str(banco.id)


async def activas(banco_id: str) -> list[Any]:
    """Las preguntas activas del banco, en el orden del listado."""
    async with unidad_de_trabajo() as session:
        resultado = await SQLAlchemyPreguntaRepository(session).filtrar(uuid.UUID(banco_id))
    return resultado.preguntas


async def dar_de_baja_todas(banco_id: str) -> None:
    """Da de baja lógica todas las preguntas del banco."""
    async with unidad_de_trabajo() as session:
        repo = SQLAlchemyPreguntaRepository(session)
        for pregunta in (await repo.filtrar(uuid.UUID(banco_id))).preguntas:
            pregunta.eliminar()
            await repo.actualizar(pregunta)


async def enviar(
    banco_id: str, contenido: dict, headers: dict[str, str], vista_previa: bool = False
) -> Response:
    """Llama a la vista previa o a la importación."""
    ruta = "/preguntas/importacion" + ("/vista-previa" if vista_previa else "")
    transporte = ASGITransport(app=app, raise_app_exceptions=False)
    async with AsyncClient(transport=transporte, base_url="http://test") as client:
        return await client.post(
            ruta, json={"banco_id": banco_id, "archivo": contenido}, headers=headers
        )
