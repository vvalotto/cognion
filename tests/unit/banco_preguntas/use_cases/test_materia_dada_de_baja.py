"""Servicio de autorización de materia y materia dada de baja (`US-RT-10`, `BAN-PR-03`/`04`)."""

from __future__ import annotations

import uuid
from unittest.mock import AsyncMock

import pytest

from src.banco_preguntas.entities.banco import Banco
from src.banco_preguntas.entities.dificultad import Dificultad
from src.banco_preguntas.entities.errors import (
    BancoNoExiste,
    MateriaDeshabilitada,
    MateriaNoAutorizada,
)
from src.banco_preguntas.entities.importacion_preguntas import (
    LecturaDePregunta,
    PreguntaPorImportar,
)
from src.banco_preguntas.entities.importancia import Importancia
from src.banco_preguntas.entities.materia import Materia
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.banco_preguntas.use_cases.cargar_pregunta_opcion_multiple import (
    CargarPreguntaOpcionMultipleUseCase,
)
from src.banco_preguntas.use_cases.cargar_pregunta_verdadero_falso import (
    CargarPreguntaVerdaderoFalsoUseCase,
)
from src.banco_preguntas.use_cases.importar_preguntas import ImportarPreguntasUseCase
from src.banco_preguntas.use_cases.previsualizar_importacion import (
    PrevisualizarImportacionUseCase,
)
from tests.unit.inc2._fakes import (
    DOCENTE_DE_PRUEBA,
    FakeBancoRepository,
    FakeComisionConsultaPort,
    FakeMateriaRepository,
    FakePreguntaRepository,
    crear_verificador,
)

pytestmark = pytest.mark.historia("US-RT-10")

METADATOS = MetadatosPregunta("¿Sí?", "U1", "T1", Dificultad.BAJO, Importancia.BAJO)


async def _escenario(*, materia_activa: bool):
    materias = FakeMateriaRepository()
    materia = Materia.crear("Ingeniería de Software")
    materia.activa = materia_activa
    await materias.guardar(materia)
    bancos = FakeBancoRepository()
    banco = Banco.crear(materia.id)
    await bancos.guardar(banco)
    return crear_verificador(bancos, FakeComisionConsultaPort(), materias), banco


async def test_el_servicio_rechaza_a_un_docente_sin_identificador():
    verificador, banco = await _escenario(materia_activa=True)

    with pytest.raises(MateriaNoAutorizada):
        await verificador.verificar(banco.id, None)  # type: ignore[arg-type]


async def test_el_servicio_rechaza_un_banco_inexistente():
    verificador, _ = await _escenario(materia_activa=True)

    with pytest.raises(BancoNoExiste):
        await verificador.verificar(uuid.uuid4(), DOCENTE_DE_PRUEBA)


async def test_una_materia_dada_de_baja_se_consulta():
    verificador, banco = await _escenario(materia_activa=False)

    assert (await verificador.verificar(banco.id, DOCENTE_DE_PRUEBA)).id == banco.id


async def test_una_materia_dada_de_baja_no_admite_cargar():
    verificador, banco = await _escenario(materia_activa=False)

    with pytest.raises(MateriaDeshabilitada):
        await verificador.verificar_para_cargar(banco.id, DOCENTE_DE_PRUEBA)


async def test_una_materia_activa_admite_cargar():
    verificador, banco = await _escenario(materia_activa=True)

    assert (await verificador.verificar_para_cargar(banco.id, DOCENTE_DE_PRUEBA)).id == banco.id


async def test_no_se_carga_ninguna_pregunta_en_una_materia_dada_de_baja():
    verificador, banco = await _escenario(materia_activa=False)
    preguntas = FakePreguntaRepository()

    with pytest.raises(MateriaDeshabilitada):
        await CargarPreguntaVerdaderoFalsoUseCase(preguntas, verificador).execute(
            banco.id, METADATOS, True, docente_id=DOCENTE_DE_PRUEBA
        )
    with pytest.raises(MateriaDeshabilitada):
        await CargarPreguntaOpcionMultipleUseCase(preguntas, verificador).execute(
            banco.id, METADATOS, [], docente_id=DOCENTE_DE_PRUEBA
        )

    assert preguntas.preguntas == {}


async def test_no_se_importa_a_una_materia_dada_de_baja():
    verificador, banco = await _escenario(materia_activa=False)
    preguntas = AsyncMock()
    previsualizar = PrevisualizarImportacionUseCase(preguntas, verificador)
    lectura = LecturaDePregunta(
        1, "A", pregunta=PreguntaPorImportar(1, METADATOS, respuesta_correcta=True)
    )

    with pytest.raises(MateriaDeshabilitada):
        await ImportarPreguntasUseCase(previsualizar, preguntas, verificador).execute(
            banco.id, [lectura], docente_id=DOCENTE_DE_PRUEBA
        )

    preguntas.guardar.assert_not_called()
