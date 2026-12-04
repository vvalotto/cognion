import uuid

from src.banco_preguntas.entities.materia import Materia
from src.banco_preguntas.frameworks.repositories.materia_repository import (
    SQLAlchemyMateriaRepository,
)
from src.identidad.frameworks.conexiones import MATERIAS


class TestMateriaPortInProcessIntegration:
    async def test_obtener_resuelve_materia_persistida_por_banco_preguntas(self, session):
        materia_repo = SQLAlchemyMateriaRepository(session)
        materia = Materia.crear(f"Ingeniería de Software {uuid.uuid4()}")
        await materia_repo.guardar(materia)
        await session.commit()

        puerto = MATERIAS.obtener(session)
        resultado = await puerto.obtener(materia.id)

        assert resultado is not None
        assert resultado.id == materia.id
        assert resultado.nombre == materia.nombre

    async def test_obtener_materia_inexistente_retorna_none(self, session):
        puerto = MATERIAS.obtener(session)

        assert await puerto.obtener(uuid.uuid4()) is None
