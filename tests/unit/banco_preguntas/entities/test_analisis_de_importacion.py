"""Análisis de la importación: errores, duplicadas y pares nuevos (`US-MF-01`)."""

from __future__ import annotations

import uuid

import pytest

from src.banco_preguntas.entities.dificultad import Dificultad
from src.banco_preguntas.entities.importacion_preguntas import (
    ErrorDePregunta,
    LecturaDePregunta,
    PreguntaPorImportar,
    analizar_importacion,
)
from src.banco_preguntas.entities.importancia import Importancia
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.banco_preguntas.entities.opcion import Opcion
from src.banco_preguntas.entities.pregunta_plantilla import (
    PreguntaPlantillaOpcionMultiple,
    PreguntaPlantillaVerdaderoFalso,
)

pytestmark = pytest.mark.historia("US-MF-01")


def _metadatos(texto: str, tema: str = "Verificación") -> MetadatosPregunta:
    return MetadatosPregunta(texto, "Calidad", tema, Dificultad.MEDIO, Importancia.ALTO)


def _opciones(*textos: str, correcta: int = 0) -> tuple[Opcion, ...]:
    return tuple(Opcion(t, i == correcta) for i, t in enumerate(textos))


def _om(posicion: int, texto: str, *textos: str, correcta: int = 0, tema: str = "Verificación"):
    opciones = _opciones(*(textos or ("Uno", "Dos")), correcta=correcta)
    pregunta = PreguntaPorImportar(posicion, _metadatos(texto, tema), opciones)
    return LecturaDePregunta(posicion, texto, opciones=opciones, pregunta=pregunta)


def _vf(posicion: int, texto: str):
    pregunta = PreguntaPorImportar(posicion, _metadatos(texto), respuesta_correcta=False)
    return LecturaDePregunta(posicion, texto, pregunta=pregunta)


def _en_banco(texto: str, *textos: str):
    return PreguntaPlantillaOpcionMultiple.crear(
        uuid.uuid4(), _metadatos(texto), list(_opciones(*(textos or ("Uno", "Dos"))))
    )


def test_todas_nuevas_se_importan_en_el_orden_del_archivo() -> None:
    analisis = analizar_importacion([_om(1, "A"), _vf(2, "B")], [])

    assert [p.posicion for p in analisis.a_importar] == [1, 2]
    assert analisis.total == 2
    assert analisis.errores == () and analisis.duplicadas == ()


def test_duplicada_ignora_mayusculas_espacios_orden_y_cual_es_la_correcta() -> None:
    existente = _en_banco("¿Qué es   verificar?", "Revisar", "Validar")

    analisis = analizar_importacion(
        [_om(1, "  ¿qué ES verificar? ", "VALIDAR", " revisar ", correcta=0)], [existente]
    )

    assert analisis.a_importar == ()
    assert [(d.posicion, d.posicion_original) for d in analisis.duplicadas] == [(1, None)]


@pytest.mark.parametrize(
    "lectura",
    [
        _om(1, "¿Que es verificar?"),  # sin tilde
        _om(1, "¿Qué es verificar?", "Uno", "Tres"),  # otras opciones
        _vf(1, "¿Qué es verificar?"),  # otro tipo
    ],
)
def test_no_es_duplicada(lectura: LecturaDePregunta) -> None:
    analisis = analizar_importacion([lectura], [_en_banco("¿Qué es verificar?")])

    assert len(analisis.a_importar) == 1


def test_repetida_dentro_del_archivo_se_importa_la_primera() -> None:
    analisis = analizar_importacion([_vf(1, "Igual"), _vf(2, "igual")], [])

    assert [p.posicion for p in analisis.a_importar] == [1]
    assert [(d.posicion, d.posicion_original) for d in analisis.duplicadas] == [(2, 1)]


def test_verdadero_falso_en_el_banco_se_compara_por_enunciado() -> None:
    existente = PreguntaPlantillaVerdaderoFalso.crear(uuid.uuid4(), _metadatos("Igual"), True)

    analisis = analizar_importacion([_vf(1, "Igual")], [existente])

    assert len(analisis.duplicadas) == 1


def test_con_un_error_no_hay_nada_para_importar() -> None:
    con_error = LecturaDePregunta(2, "Mala", (ErrorDePregunta(2, "Mala", "tema", "Falta."),))

    analisis = analizar_importacion([_om(1, "A"), con_error], [])

    assert analisis.a_importar == ()
    assert [e.campo for e in analisis.errores] == ["tema"]


def test_la_regla_de_opciones_se_informa_junto_con_los_otros_errores() -> None:
    lectura = LecturaDePregunta(
        1,
        "Mala",
        errores=(ErrorDePregunta(1, "Mala", "dificultad", "Inválida."),),
        opciones=(Opcion("a", True), Opcion("b", True)),
    )

    analisis = analizar_importacion([lectura], [])

    assert [e.campo for e in analisis.errores] == ["dificultad", "opciones"]


def test_pares_nuevos_sin_repetir_y_solo_de_las_que_se_importan() -> None:
    analisis = analizar_importacion(
        [
            _om(1, "A", tema="Verificacion"),
            _om(2, "B", tema="Verificacion"),
            _om(3, "Ya está", tema="Solo en una duplicada"),
            _om(4, "C"),
        ],
        [_en_banco("Ya está")],
    )

    assert analisis.pares_nuevos == (("Calidad", "Verificacion"),)
    assert analisis.activas_en_banco == 1


@pytest.mark.parametrize("lectura", [_om(1, "A"), _vf(1, "B")])
def test_crear_plantilla_conserva_tipo_y_metadatos(lectura: LecturaDePregunta) -> None:
    banco_id = uuid.uuid4()
    assert lectura.pregunta is not None

    plantilla = lectura.pregunta.crear_plantilla(banco_id)

    assert plantilla.banco_id == banco_id and plantilla.activa
    assert plantilla.metadatos == lectura.pregunta.metadatos
    assert isinstance(plantilla, PreguntaPlantillaOpcionMultiple) is (
        lectura.pregunta.es_opcion_multiple
    )
