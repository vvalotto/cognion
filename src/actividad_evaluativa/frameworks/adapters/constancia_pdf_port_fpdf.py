"""Adaptador de `ConstanciaPdfPort` con `fpdf2` (`US-MF-03`, `ADR-037`).

Recibe la constancia ya armada y la dibuja en A4; no decide contenido ni toca la base. El armado
corre en un hilo aparte (`asyncio.to_thread`) para no frenar el loop de eventos, que comparte con las
sesiones en vivo (`IM-05`). La fuente (DejaVu Sans, licencia libre) viaja en `fuentes/` y se incrusta solo
con los caracteres usados: las fuentes estándar de PDF no cubren más que Latin-1.
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos

from src.actividad_evaluativa.entities.constancia import (
    ConstanciaEvaluacion,
    PreguntaDeConstancia,
)
from src.actividad_evaluativa.entities.ports.constancia_pdf_port import ConstanciaPdfPort

_FUENTES = Path(__file__).parent / "fuentes"
_FAMILIA = "DejaVu"
_AZUL = (29, 117, 181)
_GRIS = (112, 112, 112)
_LINEA = (201, 209, 215)
_VERDE = (47, 125, 80)
_ROJO = (220, 38, 38)
_MARGEN = 20
_ALTO_LINEA = 5.2
_ANCHO_ETIQUETA = 28


class _Documento(FPDF):
    """Página A4 con el pie de cada hoja: identificador, hora de generación y numeración."""

    def __init__(self, pie: str) -> None:
        """Arma el documento con el texto del pie y la fuente incrustada."""
        super().__init__(format="A4", unit="mm")
        self._pie = pie
        self.set_margins(_MARGEN, 18, _MARGEN)
        self.set_auto_page_break(auto=True, margin=22)
        self.add_font(_FAMILIA, "", str(_FUENTES / "DejaVuSans.ttf"))
        self.add_font(_FAMILIA, "B", str(_FUENTES / "DejaVuSans-Bold.ttf"))
        self.alias_nb_pages()

    def footer(self) -> None:
        """Dibuja la línea y el pie de la hoja actual."""
        self.set_y(-16)
        self.set_draw_color(*_LINEA)
        self.line(_MARGEN, self.get_y(), self.w - _MARGEN, self.get_y())
        self.set_font(_FAMILIA, "", 7.5)
        self.set_text_color(*_GRIS)
        self.cell(self.epw - 25, 6, self._pie, new_x=XPos.RIGHT, new_y=YPos.TOP)
        self.cell(25, 6, f"Página {self.page_no()} de {{nb}}", align="R")


def _alto(pdf: FPDF, ancho: float, texto: str) -> float:
    """Alto que ocuparía `texto` con la fuente actual, sin dibujarlo."""
    lineas = pdf.multi_cell(ancho, _ALTO_LINEA, texto, dry_run=True, output="LINES")
    assert isinstance(lineas, list)
    return len(lineas) * _ALTO_LINEA


def _encabezado(pdf: _Documento) -> None:
    """Marca y título del documento."""
    pdf.set_font(_FAMILIA, "B", 11)
    pdf.set_text_color(*_AZUL)
    pdf.cell(0, 6, "Cognión", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
    pdf.set_font(_FAMILIA, "B", 17)
    pdf.set_text_color(43, 43, 43)
    pdf.cell(0, 10, "Constancia de evaluación", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")


def _linea(pdf: _Documento) -> None:
    """Separador horizontal."""
    pdf.ln(2)
    pdf.set_draw_color(*_LINEA)
    pdf.line(_MARGEN, pdf.get_y(), pdf.w - _MARGEN, pdf.get_y())
    pdf.ln(4)


def _datos(pdf: _Documento, constancia: ConstanciaEvaluacion) -> None:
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
        pdf.set_font(_FAMILIA, "", 9.5)
        pdf.set_text_color(*_GRIS)
        pdf.cell(_ANCHO_ETIQUETA, _ALTO_LINEA, etiqueta, new_x=XPos.RIGHT, new_y=YPos.TOP)
        pdf.set_text_color(43, 43, 43)
        pdf.multi_cell(
            ancho_valor, _ALTO_LINEA, valor, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L"
        )


def _pregunta(pdf: _Documento, pregunta: PreguntaDeConstancia) -> None:
    """Enunciado, respuesta y, solo si falló, la respuesta correcta; sin cortar entre hojas."""
    ancho = pdf.epw
    enunciado = f"{pregunta.numero}. {pregunta.enunciado}"
    veredicto = "Correcta" if pregunta.es_correcta else "Incorrecta"
    respuesta = f"Respuesta: {pregunta.respuesta} — {veredicto}"
    pdf.set_font(_FAMILIA, "B", 10)
    alto = _alto(pdf, ancho, enunciado)
    pdf.set_font(_FAMILIA, "", 10)
    alto += _alto(pdf, ancho, respuesta)
    if pregunta.respuesta_correcta is not None:
        alto += _alto(pdf, ancho, f"Respuesta correcta: {pregunta.respuesta_correcta}")
    if pdf.will_page_break(alto + 4):
        pdf.add_page()
    pdf.ln(3)
    pdf.set_font(_FAMILIA, "B", 10)
    pdf.set_text_color(43, 43, 43)
    pdf.multi_cell(ancho, _ALTO_LINEA, enunciado, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
    pdf.set_font(_FAMILIA, "", 10)
    pdf.set_text_color(*(_VERDE if pregunta.es_correcta else _ROJO))
    pdf.multi_cell(ancho, _ALTO_LINEA, respuesta, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="L")
    if pregunta.respuesta_correcta is not None:
        pdf.set_text_color(*_GRIS)
        pdf.multi_cell(
            ancho,
            _ALTO_LINEA,
            f"Respuesta correcta: {pregunta.respuesta_correcta}",
            new_x=XPos.LMARGIN,
            new_y=YPos.NEXT,
            align="L",
        )


def dibujar(constancia: ConstanciaEvaluacion) -> bytes:
    """Genera el PDF completo de la constancia. Función síncrona, pensada para un hilo aparte."""
    pie = f"Evaluación {constancia.evaluacion_id} · Generado el {constancia.generada}"
    pdf = _Documento(pie)
    pdf.set_title(f"Constancia de evaluación — {constancia.actividad}")
    pdf.set_author("Cognión")
    pdf.add_page()
    _encabezado(pdf)
    _linea(pdf)
    _datos(pdf, constancia)
    _linea(pdf)
    pdf.set_font(_FAMILIA, "B", 12)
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
