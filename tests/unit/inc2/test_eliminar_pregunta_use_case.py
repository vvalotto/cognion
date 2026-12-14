import uuid

import pytest

from src.banco_preguntas.entities.banco import Banco
from src.banco_preguntas.entities.dificultad import Dificultad
from src.banco_preguntas.entities.errors import (
    MateriaNoAutorizada,
    PreguntaNoExiste,
    PreguntaYaEliminada,
)
from src.banco_preguntas.entities.eventos import PreguntaEliminada
from src.banco_preguntas.entities.importancia import Importancia
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.banco_preguntas.entities.opcion import Opcion
from src.banco_preguntas.entities.pregunta_plantilla import (
    PreguntaPlantillaOpcionMultiple,
    PreguntaPlantillaVerdaderoFalso,
)
from src.banco_preguntas.use_cases.eliminar_pregunta import EliminarPreguntaUseCase
from src.banco_preguntas.use_cases.verificar_pregunta_en_uso import VerificarPreguntaEnUsoService
from tests.unit.inc2._fakes import (
    DOCENTE_DE_PRUEBA,
    FakeBancoRepository,
    FakeComisionConsultaPort,
    FakePreguntaRepository,
    FakeUsoDePreguntasPort,
    crear_verificador,
)


def _uso(pregunta_repo, banco_repo):
    return VerificarPreguntaEnUsoService(FakeUsoDePreguntasPort(), pregunta_repo, banco_repo)


async def _con_banco(pregunta, banco_repo):
    """Registra el banco de la pregunta, que el verificador de uso consulta."""
    banco = Banco.crear(uuid.uuid4())
    pregunta.banco_id = banco.id
    await banco_repo.guardar(banco)


def _pregunta_om() -> PreguntaPlantillaOpcionMultiple:
    return PreguntaPlantillaOpcionMultiple.crear(
        banco_id=uuid.uuid4(),
        metadatos=MetadatosPregunta(
            texto="¿Cuál es la capital de Entre Ríos?",
            unidad_tematica="Unidad 1",
            tema="Arquitectura",
            dificultad=Dificultad.MEDIO,
            importancia=Importancia.ALTO,
        ),
        opciones=[
            Opcion(texto="Paraná", es_correcta=True),
            Opcion(texto="Concordia", es_correcta=False),
        ],
    )


def _pregunta_vf() -> PreguntaPlantillaVerdaderoFalso:
    return PreguntaPlantillaVerdaderoFalso.crear(
        banco_id=uuid.uuid4(),
        metadatos=MetadatosPregunta(
            texto="El sol es una estrella.",
            unidad_tematica="Unidad 1",
            tema="Astronomía",
            dificultad=Dificultad.MEDIO,
            importancia=Importancia.ALTO,
        ),
        respuesta_correcta=True,
    )


class TestEliminarPreguntaUseCase:
    async def test_elimina_pregunta_opcion_multiple(self):
        pregunta_repo = FakePreguntaRepository()
        banco_repo = FakeBancoRepository()
        pregunta = _pregunta_om()
        await _con_banco(pregunta, banco_repo)
        await pregunta_repo.guardar(pregunta)
        use_case = EliminarPreguntaUseCase(
            pregunta_repo,
            crear_verificador(banco_repo, FakeComisionConsultaPort()),
            _uso(pregunta_repo, banco_repo),
        )

        eliminada, evento = await use_case.execute(
            pregunta_id=pregunta.id, docente_id=DOCENTE_DE_PRUEBA
        )

        assert eliminada.activa is False
        assert pregunta_repo.preguntas[pregunta.id].activa is False
        assert isinstance(evento, PreguntaEliminada)
        assert evento.pregunta_id == pregunta.id
        assert evento.banco_id == pregunta.banco_id

    async def test_elimina_pregunta_verdadero_falso(self):
        pregunta_repo = FakePreguntaRepository()
        banco_repo = FakeBancoRepository()
        pregunta = _pregunta_vf()
        await _con_banco(pregunta, banco_repo)
        await pregunta_repo.guardar(pregunta)
        use_case = EliminarPreguntaUseCase(
            pregunta_repo,
            crear_verificador(banco_repo, FakeComisionConsultaPort()),
            _uso(pregunta_repo, banco_repo),
        )

        eliminada, evento = await use_case.execute(
            pregunta_id=pregunta.id, docente_id=DOCENTE_DE_PRUEBA
        )

        assert eliminada.activa is False
        assert isinstance(evento, PreguntaEliminada)

    async def test_rechaza_pregunta_inexistente(self):
        pregunta_repo = FakePreguntaRepository()
        banco_repo = FakeBancoRepository()
        use_case = EliminarPreguntaUseCase(
            pregunta_repo,
            crear_verificador(banco_repo, FakeComisionConsultaPort()),
            _uso(pregunta_repo, banco_repo),
        )

        with pytest.raises(PreguntaNoExiste):
            await use_case.execute(pregunta_id=uuid.uuid4(), docente_id=DOCENTE_DE_PRUEBA)

    async def test_rechaza_pregunta_ya_eliminada(self):
        pregunta_repo = FakePreguntaRepository()
        banco_repo = FakeBancoRepository()
        pregunta = _pregunta_vf()
        pregunta.activa = False
        await _con_banco(pregunta, banco_repo)
        await pregunta_repo.guardar(pregunta)
        use_case = EliminarPreguntaUseCase(
            pregunta_repo,
            crear_verificador(banco_repo, FakeComisionConsultaPort()),
            _uso(pregunta_repo, banco_repo),
        )

        with pytest.raises(PreguntaYaEliminada):
            await use_case.execute(pregunta_id=pregunta.id, docente_id=DOCENTE_DE_PRUEBA)

    async def test_rechaza_docente_sin_comision_en_la_materia(self):
        """`US-ADJ-57`: `docente_id` sin ninguna Comisión asignada en la materia del banco."""
        pregunta_repo = FakePreguntaRepository()
        banco_repo = FakeBancoRepository()
        comision_consulta = FakeComisionConsultaPort()
        pregunta = _pregunta_om()
        banco = Banco.crear(uuid.uuid4())
        pregunta.banco_id = banco.id
        await pregunta_repo.guardar(pregunta)
        await banco_repo.guardar(banco)
        use_case = EliminarPreguntaUseCase(
            pregunta_repo,
            crear_verificador(banco_repo, comision_consulta),
            _uso(pregunta_repo, banco_repo),
        )

        with pytest.raises(MateriaNoAutorizada):
            await use_case.execute(pregunta_id=pregunta.id, docente_id=uuid.uuid4())
