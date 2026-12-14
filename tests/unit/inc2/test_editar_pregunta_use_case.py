import uuid

import pytest

from src.banco_preguntas.entities.banco import Banco
from src.banco_preguntas.entities.dificultad import Dificultad
from src.banco_preguntas.entities.errors import (
    MateriaNoAutorizada,
    OpcionesInvalidas,
    PreguntaInactiva,
    PreguntaNoExiste,
)
from src.banco_preguntas.entities.eventos import PreguntaEditada
from src.banco_preguntas.entities.importancia import Importancia
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.banco_preguntas.entities.opcion import Opcion
from src.banco_preguntas.entities.pregunta_plantilla import (
    PreguntaPlantillaOpcionMultiple,
    PreguntaPlantillaVerdaderoFalso,
)
from src.banco_preguntas.use_cases.editar_pregunta import EditarPreguntaUseCase
from src.banco_preguntas.use_cases.verificar_autorizacion_materia import (
    VerificarAutorizacionMateriaService,
)
from src.banco_preguntas.use_cases.verificar_pregunta_en_uso import VerificarPreguntaEnUsoService
from tests.unit.inc2._fakes import (
    DOCENTE_DE_PRUEBA,
    FakeBancoRepository,
    FakeComisionConsultaPort,
    FakeMateriaRepository,
    FakePreguntaRepository,
    FakeUsoDePreguntasPort,
)


def _caso(pregunta_repo, banco_repo=None, comision_consulta=None):
    banco_repo = banco_repo or FakeBancoRepository()
    return EditarPreguntaUseCase(
        pregunta_repo,
        VerificarAutorizacionMateriaService(
            banco_repo, comision_consulta or FakeComisionConsultaPort(), FakeMateriaRepository()
        ),
        VerificarPreguntaEnUsoService(FakeUsoDePreguntasPort(), pregunta_repo, banco_repo),
    )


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


class TestEditarPreguntaUseCase:
    async def test_edita_pregunta_opcion_multiple(self):
        pregunta_repo = FakePreguntaRepository()
        pregunta = _pregunta_om()
        banco_repo = FakeBancoRepository()
        await _con_banco(pregunta, banco_repo)
        await pregunta_repo.guardar(pregunta)
        use_case = _caso(pregunta_repo, banco_repo)
        nuevas_opciones = [
            Opcion(texto="Paraná", es_correcta=False),
            Opcion(texto="Concordia", es_correcta=True),
        ]

        editada, evento = await use_case.execute(
            pregunta_id=pregunta.id,
            metadatos=MetadatosPregunta(
                texto="¿Cuál es la capital de la provincia de Entre Ríos?",
                unidad_tematica="Unidad 2",
                tema="Geografía",
                dificultad=Dificultad.BAJO,
                importancia=Importancia.MEDIO,
            ),
            opciones=nuevas_opciones,
            docente_id=DOCENTE_DE_PRUEBA,
        )

        assert editada.texto == "¿Cuál es la capital de la provincia de Entre Ríos?"
        assert editada.opciones == nuevas_opciones
        assert editada.id != pregunta.id
        assert pregunta_repo.preguntas[editada.id].opciones == nuevas_opciones
        assert pregunta_repo.preguntas[pregunta.id].activa is False
        assert pregunta_repo.preguntas[pregunta.id].texto == "¿Cuál es la capital de Entre Ríos?"
        assert isinstance(evento, PreguntaEditada)
        assert evento.pregunta_id == editada.id
        assert evento.version_anterior_id == pregunta.id
        assert evento.banco_id == pregunta.banco_id

    async def test_edita_pregunta_verdadero_falso(self):
        pregunta_repo = FakePreguntaRepository()
        pregunta = _pregunta_vf()
        banco_repo = FakeBancoRepository()
        await _con_banco(pregunta, banco_repo)
        await pregunta_repo.guardar(pregunta)
        use_case = _caso(pregunta_repo, banco_repo)

        editada, evento = await use_case.execute(
            pregunta_id=pregunta.id,
            metadatos=MetadatosPregunta(
                texto="La luna es una estrella.",
                unidad_tematica="Unidad 2",
                tema="Geografía",
                dificultad=Dificultad.BAJO,
                importancia=Importancia.MEDIO,
            ),
            respuesta_correcta=False,
            docente_id=DOCENTE_DE_PRUEBA,
        )

        assert editada.texto == "La luna es una estrella."
        assert editada.respuesta_correcta is False
        assert isinstance(evento, PreguntaEditada)

    async def test_rechaza_pregunta_inexistente(self):
        pregunta_repo = FakePreguntaRepository()
        use_case = _caso(pregunta_repo)

        with pytest.raises(PreguntaNoExiste):
            await use_case.execute(
                pregunta_id=uuid.uuid4(),
                metadatos=MetadatosPregunta(
                    texto="texto",
                    unidad_tematica="Unidad 1",
                    tema="Tema",
                    dificultad=Dificultad.MEDIO,
                    importancia=Importancia.ALTO,
                ),
                respuesta_correcta=True,
                docente_id=DOCENTE_DE_PRUEBA,
            )

    async def test_rechaza_edicion_sin_opcion_correcta(self):
        pregunta_repo = FakePreguntaRepository()
        banco_repo = FakeBancoRepository()
        pregunta = _pregunta_om()
        await _con_banco(pregunta, banco_repo)
        await pregunta_repo.guardar(pregunta)
        use_case = _caso(pregunta_repo, banco_repo)

        with pytest.raises(OpcionesInvalidas):
            await use_case.execute(
                pregunta_id=pregunta.id,
                metadatos=MetadatosPregunta(
                    texto=pregunta.texto,
                    unidad_tematica=pregunta.unidad_tematica,
                    tema=pregunta.tema,
                    dificultad=pregunta.dificultad,
                    importancia=pregunta.importancia,
                ),
                opciones=[
                    Opcion(texto="Paraná", es_correcta=False),
                    Opcion(texto="Concordia", es_correcta=False),
                ],
                docente_id=DOCENTE_DE_PRUEBA,
            )

    async def test_rechaza_edicion_de_pregunta_inactiva(self):
        pregunta_repo = FakePreguntaRepository()
        banco_repo = FakeBancoRepository()
        pregunta = _pregunta_vf()
        pregunta.activa = False
        await _con_banco(pregunta, banco_repo)
        await pregunta_repo.guardar(pregunta)
        use_case = _caso(pregunta_repo, banco_repo)

        with pytest.raises(PreguntaInactiva):
            await use_case.execute(
                pregunta_id=pregunta.id,
                metadatos=MetadatosPregunta(
                    texto=pregunta.texto,
                    unidad_tematica=pregunta.unidad_tematica,
                    tema=pregunta.tema,
                    dificultad=pregunta.dificultad,
                    importancia=pregunta.importancia,
                ),
                respuesta_correcta=pregunta.respuesta_correcta,
                docente_id=DOCENTE_DE_PRUEBA,
            )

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
        use_case = _caso(pregunta_repo, banco_repo, comision_consulta)

        with pytest.raises(MateriaNoAutorizada):
            await use_case.execute(
                pregunta_id=pregunta.id,
                metadatos=MetadatosPregunta(
                    texto=pregunta.texto,
                    unidad_tematica=pregunta.unidad_tematica,
                    tema=pregunta.tema,
                    dificultad=pregunta.dificultad,
                    importancia=pregunta.importancia,
                ),
                opciones=pregunta.opciones,
                docente_id=uuid.uuid4(),
            )
