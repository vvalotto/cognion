"""`ConstanciaPdfPortFpdf`: el PDF que se dibuja tiene el contenido de la constancia."""

import io
from uuid import uuid4

import pytest
from pypdf import PdfReader

from src.actividad_evaluativa.entities.constancia import ConstanciaEvaluacion, PreguntaDeConstancia
from src.actividad_evaluativa.frameworks.adapters.constancia_pdf_port_fpdf import (
    ConstanciaPdfPortFpdf,
)

pytestmark = pytest.mark.historia("US-MF-03")


def _constancia(preguntas):
    return ConstanciaEvaluacion(
        evaluacion_id=uuid4(),
        estudiante="María Ñandú González",
        email="maria@ejemplo.edu.ar",
        materia="Ingeniería de Software",
        comision="Lunes 18 a 20",
        actividad="Autoevaluación: Unidad 1",
        finalizada="09/08/2026 14:32",
        generada="09/08/2026 14:40",
        cantidad_correctas=1,
        cantidad_preguntas=len(preguntas),
        preguntas=preguntas,
    )


def _pregunta(numero, *, correcta=None, enunciado="¿Qué es un “requerimiento”?"):
    return PreguntaDeConstancia(
        numero=numero,
        enunciado=enunciado,
        respuesta="Una necesidad",
        es_correcta=correcta is None,
        respuesta_correcta=correcta,
    )


async def _leer(constancia):
    contenido = await ConstanciaPdfPortFpdf().generar(constancia)
    lector = PdfReader(io.BytesIO(contenido))
    return contenido, lector, "\n".join(pagina.extract_text() for pagina in lector.pages)


async def test_genera_un_pdf_con_los_datos_y_las_preguntas():
    contenido, lector, texto = await _leer(
        _constancia([_pregunta(1), _pregunta(2, correcta="Un deseo")])
    )

    assert contenido.startswith(b"%PDF")
    assert len(lector.pages) == 1
    for esperado in (
        "María Ñandú González",
        "maria@ejemplo.edu.ar",
        "Ingeniería de Software",
        "Lunes 18 a 20",
        "Autoevaluación: Unidad 1",
        "09/08/2026 14:32",
        "Una necesidad",
        "Un deseo",
    ):
        assert esperado in texto


async def test_muchas_preguntas_siguen_en_otra_hoja():
    _, lector, texto = await _leer(
        _constancia([_pregunta(n, correcta="Algo" if n % 2 else None) for n in range(1, 51)])
    )

    assert len(lector.pages) > 1
    assert f"Página 1 de {len(lector.pages)}" in texto


async def test_un_caracter_sin_glifo_no_rompe_la_generacion():
    contenido, _, _ = await _leer(_constancia([_pregunta(1, enunciado="Emoji 😀 y 日本語")]))

    assert contenido.startswith(b"%PDF")
