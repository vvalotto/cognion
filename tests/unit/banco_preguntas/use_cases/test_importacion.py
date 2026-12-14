"""Casos de uso de vista previa e importación (`US-MF-01`)."""

from __future__ import annotations

import asyncio
import uuid
from unittest.mock import AsyncMock

import pytest

from src.banco_preguntas.entities.banco import Banco
from src.banco_preguntas.entities.dificultad import Dificultad
from src.banco_preguntas.entities.errors import (
    BancoNoExiste,
    ImportacionInvalida,
    MateriaNoAutorizada,
)
from src.banco_preguntas.entities.importacion_preguntas import (
    ErrorDePregunta,
    LecturaDePregunta,
    PreguntaPorImportar,
)
from src.banco_preguntas.entities.importancia import Importancia
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.banco_preguntas.entities.resultado_paginado_preguntas import ResultadoPaginadoPreguntas
from src.banco_preguntas.use_cases.importar_preguntas import ImportarPreguntasUseCase
from src.banco_preguntas.use_cases.previsualizar_importacion import (
    PrevisualizarImportacionUseCase,
)
from tests.unit.inc2._fakes import DOCENTE_DE_PRUEBA, crear_verificador

pytestmark = pytest.mark.historia("US-MF-01")


def _lectura(posicion: int, texto: str) -> LecturaDePregunta:
    metadatos = MetadatosPregunta(texto, "U", "T", Dificultad.BAJO, Importancia.BAJO)
    pregunta = PreguntaPorImportar(posicion, metadatos, respuesta_correcta=True)
    return LecturaDePregunta(posicion, texto, pregunta=pregunta)


def _armar(existe: bool = True, asignado: bool = True):
    bancos, preguntas, comisiones = AsyncMock(), AsyncMock(), AsyncMock()
    banco = Banco.crear(uuid.uuid4()) if existe else None
    bancos.obtener_por_id.return_value = banco
    preguntas.filtrar.return_value = ResultadoPaginadoPreguntas(preguntas=[], total=0)
    comisiones.esta_asignado_a_materia.return_value = asignado
    verificador = crear_verificador(bancos, comisiones)
    previsualizar = PrevisualizarImportacionUseCase(preguntas, verificador)
    return previsualizar, ImportarPreguntasUseCase(previsualizar, preguntas, verificador), preguntas


def test_la_vista_previa_no_escribe() -> None:
    previsualizar, _, repo = _armar()

    analisis = asyncio.run(
        previsualizar.execute(uuid.uuid4(), [_lectura(1, "A")], docente_id=DOCENTE_DE_PRUEBA)
    )

    assert len(analisis.a_importar) == 1
    repo.guardar.assert_not_called()


def test_importar_guarda_cada_nueva_y_cuenta() -> None:
    _, importar, repo = _armar()
    lecturas = [_lectura(1, "A"), _lectura(2, "B"), _lectura(3, "a")]

    resultado = asyncio.run(importar.execute(uuid.uuid4(), lecturas, docente_id=DOCENTE_DE_PRUEBA))

    assert (resultado.agregadas, resultado.omitidas, resultado.total_activas) == (2, 1, 2)
    assert repo.guardar.await_count == 2


@pytest.mark.parametrize(
    ("lecturas", "rechazo"),
    [
        ([], "El archivo no trae preguntas."),
        (
            [_lectura(1, "A"), LecturaDePregunta(2, None, (ErrorDePregunta(2, None, "x", "y"),))],
            None,
        ),
    ],
)
def test_importar_un_archivo_invalido_no_guarda_nada(lecturas, rechazo) -> None:
    _, importar, repo = _armar()

    with pytest.raises(ImportacionInvalida):
        asyncio.run(importar.execute(uuid.uuid4(), lecturas, rechazo, docente_id=DOCENTE_DE_PRUEBA))

    repo.guardar.assert_not_called()


@pytest.mark.parametrize(
    ("opciones", "error"),
    [({"existe": False}, BancoNoExiste), ({"asignado": False}, MateriaNoAutorizada)],
)
def test_autoriza_antes_que_nada(opciones: dict, error: type[Exception]) -> None:
    _, importar, repo = _armar(**opciones)

    with pytest.raises(error):
        asyncio.run(importar.execute(uuid.uuid4(), [], "Rechazado.", docente_id=uuid.uuid4()))

    repo.filtrar.assert_not_called()
