"""`US-RT-07`: el repositorio de materias guarda los cambios y borra la materia con su banco."""

from __future__ import annotations

import uuid

import pytest

from src.banco_preguntas.entities.banco import Banco
from src.banco_preguntas.entities.materia import Materia
from src.banco_preguntas.frameworks.repositories.banco_repository import (
    SQLAlchemyBancoRepository,
)
from src.banco_preguntas.frameworks.repositories.materia_repository import (
    SQLAlchemyMateriaRepository,
)

pytestmark = pytest.mark.historia("US-RT-07")


async def _con_banco(session, nombre: str | None = None) -> Materia:
    materia = Materia.crear(nombre or f"Materia {uuid.uuid4()}")
    await SQLAlchemyMateriaRepository(session).guardar(materia)
    await SQLAlchemyBancoRepository(session).guardar(Banco.crear(materia.id))
    await session.commit()
    return materia


async def test_actualizar_guarda_el_nombre_y_el_estado(session):
    repo = SQLAlchemyMateriaRepository(session)
    materia = await _con_banco(session)

    materia.renombrar(f"Nuevo {uuid.uuid4()}")
    materia.deshabilitar()
    await repo.actualizar(materia)
    await session.commit()
    session.expire_all()

    guardada = await repo.obtener_por_id(materia.id)
    assert guardada is not None
    assert guardada.nombre == materia.nombre
    assert guardada.activa is False


async def test_actualizar_puede_volver_a_activar(session):
    repo = SQLAlchemyMateriaRepository(session)
    materia = await _con_banco(session)
    materia.deshabilitar()
    await repo.actualizar(materia)
    await session.commit()

    materia.activar()
    await repo.actualizar(materia)
    await session.commit()
    session.expire_all()

    assert (await repo.obtener_por_id(materia.id)).activa is True


async def test_eliminar_borra_la_materia_y_su_banco_sin_tocar_las_otras(session):
    repo = SQLAlchemyMateriaRepository(session)
    bancos = SQLAlchemyBancoRepository(session)
    borrada = await _con_banco(session)
    otra = await _con_banco(session)

    await repo.eliminar(borrada.id)
    await session.commit()
    session.expire_all()

    assert await repo.obtener_por_id(borrada.id) is None
    assert await bancos.obtener_por_materia_id(borrada.id) is None
    assert await repo.obtener_por_id(otra.id) is not None
    assert await bancos.obtener_por_materia_id(otra.id) is not None


async def test_eliminar_una_materia_inexistente_no_falla(session):
    await SQLAlchemyMateriaRepository(session).eliminar(uuid.uuid4())
