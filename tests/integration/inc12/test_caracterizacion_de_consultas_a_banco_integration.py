"""Caracterización de las consultas de Actividad Evaluativa a Banco (`US-12.4.1`, `AC-01`).

Fija, antes de mover código, lo que no tenía test propio: contar y listar las preguntas sorteables
(filtros, orden, baja lógica, materia sin banco) y el adaptador de materias.

Requiere una base descartable (`DATABASE_URL` inline).
"""

from __future__ import annotations

import uuid
from collections.abc import AsyncIterator
from typing import Any

import pytest
from sqlalchemy import text

from src.actividad_evaluativa.entities.ports.materia_consulta_port import MateriaDTO
from src.actividad_evaluativa.frameworks.adapters.materia_consulta_port_in_process import (
    MateriaConsultaPortInProcess,
)
from src.actividad_evaluativa.frameworks.adapters.pregunta_consulta_port_in_process import (
    PreguntaConsultaPortInProcess,
)
from src.banco_preguntas.entities.banco import Banco
from src.banco_preguntas.entities.dificultad import Dificultad
from src.banco_preguntas.entities.importancia import Importancia
from src.banco_preguntas.entities.materia import Materia
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.banco_preguntas.entities.pregunta_plantilla import PreguntaPlantillaVerdaderoFalso
from src.banco_preguntas.frameworks.repositories.banco_repository import SQLAlchemyBancoRepository
from src.banco_preguntas.frameworks.repositories.materia_repository import (
    SQLAlchemyMateriaRepository,
)
from src.banco_preguntas.frameworks.repositories.pregunta_repository import (
    SQLAlchemyPreguntaRepository,
)
from src.shared.frameworks.db import SessionLocal


async def _vaciar() -> None:
    async with SessionLocal() as sesion:
        for tabla in ("pregunta_plantilla", "banco", "materia"):
            await sesion.execute(text(f"DELETE FROM {tabla}"))
        await sesion.commit()


@pytest.fixture(autouse=True)
async def tablas_limpias() -> AsyncIterator[None]:
    """Banco vacío antes y después."""
    await _vaciar()
    yield
    await _vaciar()


async def _materia(sesion: Any, con_banco: bool = True) -> tuple[Materia, Banco | None]:
    materia = Materia.crear(f"Materia {uuid.uuid4()}")
    await SQLAlchemyMateriaRepository(sesion).guardar(materia)
    await sesion.commit()
    if not con_banco:
        return materia, None
    banco = Banco.crear(materia.id)
    await SQLAlchemyBancoRepository(sesion).guardar(banco)
    await sesion.commit()
    return materia, banco


async def _pregunta(sesion: Any, banco: Banco, unidad: str, tema: str, baja: bool = False) -> Any:
    metadatos = MetadatosPregunta("¿?", unidad, tema, Dificultad.MEDIO, Importancia.MEDIO)
    pregunta = PreguntaPlantillaVerdaderoFalso.crear(banco.id, metadatos, True)
    if baja:
        pregunta.eliminar()
    await SQLAlchemyPreguntaRepository(sesion).guardar(pregunta)
    await sesion.commit()
    return pregunta.id


async def test_cuenta_y_lista_las_activas_con_sus_filtros_y_en_orden() -> None:
    """Unidad y tema se combinan; las dadas de baja no cuentan; el orden es el de creación."""
    async with SessionLocal() as sesion:
        materia, banco = await _materia(sesion)
        assert banco is not None
        primera = await _pregunta(sesion, banco, "U1", "A")
        segunda = await _pregunta(sesion, banco, "U1", "B")
        tercera = await _pregunta(sesion, banco, "U2", "A")
        await _pregunta(sesion, banco, "U1", "A", baja=True)
        preguntas = PreguntaConsultaPortInProcess(sesion)

        assert await preguntas.contar_activas_por_materia(materia.id) == 3
        assert await preguntas.listar_ids_activas_por_materia(materia.id) == [
            primera,
            segunda,
            tercera,
        ]
        assert await preguntas.contar_activas_por_materia(materia.id, unidad="U1") == 2
        assert await preguntas.listar_ids_activas_por_materia(materia.id, tema="A") == [
            primera,
            tercera,
        ]
        assert await preguntas.listar_ids_activas_por_materia(materia.id, "U1", "A") == [primera]


async def test_una_materia_sin_banco_no_tiene_preguntas() -> None:
    """Cero y lista vacía, sin error."""
    async with SessionLocal() as sesion:
        materia, _ = await _materia(sesion, con_banco=False)
        preguntas = PreguntaConsultaPortInProcess(sesion)

        assert await preguntas.contar_activas_por_materia(materia.id) == 0
        assert await preguntas.listar_ids_activas_por_materia(materia.id) == []


async def test_la_materia_se_entrega_con_su_nombre_o_no_esta() -> None:
    """El adaptador de materias."""
    async with SessionLocal() as sesion:
        materia, _ = await _materia(sesion)
        materias = MateriaConsultaPortInProcess(sesion)

        assert await materias.obtener(materia.id) == MateriaDTO(
            id=materia.id, nombre=materia.nombre
        )
        assert await materias.obtener(uuid.uuid4()) is None
