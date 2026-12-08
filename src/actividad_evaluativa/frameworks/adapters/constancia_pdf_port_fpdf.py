"""Adaptador de `ConstanciaPdfPort` con `fpdf2` (`US-MF-03`, `ADR-037`).

Recibe la constancia ya armada y la dibuja en A4; no decide contenido ni toca la base. El armado
corre en un hilo aparte (`asyncio.to_thread`) para no frenar el loop de eventos, que comparte con las
sesiones en vivo (`IM-05`). La fuente y el pie de página comunes viven en `shared/frameworks/pdf/` (`US-MF-04b`).
"""

from __future__ import annotations

import asyncio

from fpdf.enums import XPos, YPos

from src.actividad_evaluativa.entities.constancia import (
    ConstanciaEvaluacion,
    PreguntaDeConstancia,
)
from src.actividad_evaluativa.entities.ports.constancia_pdf_port import ConstanciaPdfPort
from src.shared.frameworks.pdf.documento import (
    ALTO_LINEA,
    AZUL,
    FAMILIA,
    GRIS,
    LINEA,
    MARGEN,
    ROJO,
    VERDE,
    DocumentoPdf,
    alto_de,
)

_ANCHO_ETIQUETA = 28


def _encabezado(pdf: DocumentoPdf) -> None:
    """Marca y título del documento."""
    pdf.set_font(FAMILIA, "B", 11)
    pdf.set_text_color(*AZUL)
    pdf.cell(0, 6, "Cognión", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
    pdf.set_font(FAMILIA, "B", 17)
    pdf.set_text_color(43, 43, 43)
    pdf.cell(0, 10, "Constancia de evaluación", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")


def _linea(pdf: DocumentoPdf) -> None:
    """Separador horizontal."""
    pdf.ln(2)
    pdf.set_draw_color(*LINEA)
    pdf.line(MARGEN, pdf.get_y(), pdf.w - MARGEN, pdf.get_y())
    pdf.ln(4)


def _datos(pdf: DocumentoPdf, constancia: ConstanciaEvaluacion) -> None:
    """Estudiante, materia, actividad y fecha de finalización, etiqueta y valor en dos columnas."""
    filas = [
        ("Estudiante", constancia.estudiante),
        ("Email", constancia.email),
        ("Materia", constancia.materia),
        ("Comisión", constancia.comision),
        ("Actividad", constancia.actividad),
        ("Finalizada", constancia.finalizada),
    ]
    ancho_valor = pdf.epw - _ANCHO_ETIQUETA
    for etiqueta, valor in filas:
        pdf.set_font(FAMILIA, "", 9.5)
        pdf.set_text_color(*GRIS)
        pdf.cell(_ANCHO_ETIQUETA, ALTO_LINEA, etiqueta, new_x=XPos.RIGHT, new_y=YPos.TOP)
        pdf.set_text_color(43, 43, 43)
        pdf.multi_cell(
            ancho_valor, ALTO_LINEA, valor, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L"
        )


def _pregunta(pdf: DocumentoPdf, pregunta: PreguntaDeConstancia) -> None:
    """Enunciado, respuesta y, solo si falló, la respuesta correcta; sin cortar entre hojas."""
    ancho = pdf.epw
    enunciado = f"{pregunta.numero}. {pregunta.enunciado}"
    veredicto = "Correcta" if pregunta.es_correcta else "Incorrecta"
    respuesta = f"Respuesta: {pregunta.respuesta} — {veredicto}"
    pdf.set_font(FAMILIA, "B", 10)
    alto = alto_de(pdf, ancho, enunciado)
    pdf.set_font(FAMILIA, "", 10)
    alto += alto_de(pdf, ancho, respuesta)
    if pregunta.respuesta_correcta is not None:
        alto += alto_de(pdf, ancho, f"Respuesta correcta: {pregunta.respuesta_correcta}")
    if pdf.will_page_break(alto + 4):
        pdf.add_page()
    pdf.ln(3)
    pdf.set_font(FAMILIA, "B", 10)
    pdf.set_text_color(43, 43, 43)
    pdf.multi_cell(ancho, ALTO_LINEA, enunciado, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
    pdf.set_font(FAMILIA, "", 10)
    pdf.set_text_color(*(VERDE if pregunta.es_correcta else ROJO))
    pdf.multi_cell(ancho, ALTO_LINEA, respuesta, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
    if pregunta.respuesta_correcta is not None:
        pdf.set_text_color(*GRIS)
        pdf.multi_cell(
            ancho,
            ALTO_LINEA,
            f"Respuesta correcta: {pregunta.respuesta_correcta}",
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT,
            align="L",
        )


def dibujar(constancia: ConstanciaEvaluacion) -> bytes:
    """Genera el PDF completo de la constancia. Función síncrona, pensada para un hilo aparte."""
    pie = f"Evaluación {constancia.evaluacion_id} · Generado el {constancia.generada}"
    pdf = DocumentoPdf(pie)
    pdf.set_title(f"Constancia de evaluación — {constancia.actividad}")
    pdf.set_author("Cognión")
    pdf.add_page()
    _encabezado(pdf)
    _linea(pdf)
    _datos(pdf, constancia)
    _linea(pdf)
    pdf.set_font(FAMILIA, "B", 12)
    pdf.set_text_color(43, 43, 43)
    pdf.cell(
        0,
        8,
        f"Resultado: {constancia.cantidad_correctas} de {constancia.cantidad_preguntas} correctas",
        new_x=XPos.LMARGIN,
        new_y=YPos.NEXT,
    )
    for pregunta in constancia.preguntas:
        _pregunta(pdf, pregunta)
    return bytes(pdf.output())


class ConstanciaPdfPortFpdf(ConstanciaPdfPort):
    """Implementa `ConstanciaPdfPort` con `fpdf2`, fuera del loop de eventos."""

    async def generar(self, constancia: ConstanciaEvaluacion) -> bytes:
        """Dibuja la constancia en un hilo aparte y devuelve los bytes del PDF."""
        return await asyncio.to_thread(dibujar, constancia)
