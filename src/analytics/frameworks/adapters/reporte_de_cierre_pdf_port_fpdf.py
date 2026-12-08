"""Adaptador de `ReporteDeCierrePdfPort` con `fpdf2` (`US-MF-04b`, `ADR-037`).

Recibe la foto del cierre y la dibuja en A4; no decide contenido ni toca la base. Corre en un hilo
aparte (`asyncio.to_thread`) para no frenar el loop de eventos (`IM-05`). La fuente y el pie comunes
viven en `shared/frameworks/pdf/`.
"""

from __future__ import annotations

import asyncio
from decimal import Decimal

from fpdf.enums import XPos, YPos

from src.analytics.entities.ports.reporte_de_cierre_pdf_port import ReporteDeCierrePdfPort
from src.analytics.entities.resultado_de_cierre import ResultadoDeCierre
from src.shared.entities.hora_argentina import SIN_DATO, hora_argentina
from src.shared.frameworks.pdf.documento import (
    ALTO_LINEA,
    AZUL,
    FAMILIA,
    GRIS,
    LINEA,
    MARGEN,
    TEXTO,
    DocumentoPdf,
)

_ANCHO_ETIQUETA = 28


def _numero(valor: Decimal | None) -> str:
    """Una decimal con coma, o `—` si el componente no existe."""
    return SIN_DATO if valor is None else f"{valor:.1f}".replace(".", ",")


def _titulo(pdf: DocumentoPdf, resultado: ResultadoDeCierre) -> None:
    """Marca y título del documento."""
    pdf.set_font(FAMILIA, "B", 11)
    pdf.set_text_color(*AZUL)
    pdf.cell(0, 6, "Cognión", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font(FAMILIA, "B", 16)
    pdf.set_text_color(*TEXTO)
    pdf.multi_cell(
        0,
        9,
        f"Reporte de cierre — Comisión {resultado.encabezado.horario}",
        new_x=XPos.LMARGIN,
        new_y=YPos.NEXT,
    )
    pdf.ln(2)
    pdf.set_draw_color(*LINEA)
    pdf.line(MARGEN, pdf.get_y(), pdf.w - MARGEN, pdf.get_y())
    pdf.ln(3)


def _dato(pdf: DocumentoPdf, etiqueta: str, valor: str) -> None:
    """Etiqueta y valor en dos columnas."""
    pdf.set_font(FAMILIA, "", 9.5)
    pdf.set_text_color(*GRIS)
    pdf.cell(_ANCHO_ETIQUETA, ALTO_LINEA, etiqueta, new_x=XPos.RIGHT, new_y=YPos.TOP)
    pdf.set_text_color(*TEXTO)
    pdf.multi_cell(
        pdf.epw - _ANCHO_ETIQUETA, ALTO_LINEA, valor, new_x=XPos.LMARGIN, new_y=YPos.NEXT
    )


def _cabecera(pdf: DocumentoPdf, resultado: ResultadoDeCierre) -> None:
    """Materia, comisión, cierre y método de cálculo."""
    encabezado = resultado.encabezado
    parametros = resultado.parametros
    peso = int(parametros.peso_evaluaciones * 100)
    no_realizada = "cuenta 0" if parametros.no_realizada_cuenta_cero else "se excluye"
    _dato(pdf, "Materia", encabezado.materia_nombre)
    _dato(
        pdf,
        "Comisión",
        f"{encabezado.horario} · {len(resultado.filas)} estudiantes",
    )
    _dato(
        pdf,
        "Cerrada",
        f"{hora_argentina(resultado.cerrada_en)} por {encabezado.cerrada_por_nombre}",
    )
    _dato(
        pdf,
        "Cálculo",
        f"{resultado.politica_id} · evaluaciones {peso} % y en vivo {100 - peso} % · "
        f"evaluación no realizada: {no_realizada}",
    )
    pdf.ln(3)


def _explicacion(pdf: DocumentoPdf, resultado: ResultadoDeCierre) -> None:
    """Párrafo «Cómo se calculó»."""
    pdf.set_font(FAMILIA, "B", 10)
    pdf.set_text_color(*TEXTO)
    pdf.cell(0, 6, "Cómo se calculó", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font(FAMILIA, "", 9)
    no_realizada = (
        "una actividad no realizada o una pregunta sin responder suma 0"
        if resultado.parametros.no_realizada_cuenta_cero
        else "una actividad no realizada no se promedia y una pregunta sin responder suma 0"
    )
    pdf.multi_cell(
        0,
        4.6,
        f"Evaluaciones: promedio de 10 × correctas / total sobre las {len(resultado.actividades)} "
        f"actividades de período abierto; {no_realizada}. "
        f"En vivo: puntos acumulados en {len(resultado.sesiones)} sesiones; el máximo recibe 10 y "
        "quien faltó suma 0 en esa sesión. Final: combinación de los dos componentes; si no hay "
        "dato de uno (—), el otro pesa el 100 %. Una decimal, redondeada una sola vez al final.",
        new_x=XPos.LMARGIN,
        new_y=YPos.NEXT,
    )
    pdf.ln(3)


def _tabla(pdf: DocumentoPdf, resultado: ResultadoDeCierre) -> None:
    """Estudiantes con encabezado repetido en cada hoja."""
    pdf.set_font(FAMILIA, "", 9)
    pdf.set_text_color(*TEXTO)
    with pdf.table(
        col_widths=(pdf.epw - 76, 30, 23, 23),
        text_align=("LEFT", "RIGHT", "RIGHT", "RIGHT"),
        line_height=5.5,
        borders_layout="HORIZONTAL_LINES",
    ) as tabla:
        encabezado = tabla.row()
        for texto in ("Estudiante", "Evaluaciones", "En vivo", "Final"):
            encabezado.cell(texto, style=None)
        for fila in resultado.filas:
            celdas = tabla.row()
            celdas.cell(fila.nombre)
            celdas.cell(_numero(fila.evaluaciones))
            celdas.cell(_numero(fila.en_vivo))
            celdas.cell(_numero(fila.final))
    pdf.ln(3)


def _consideradas(pdf: DocumentoPdf, resultado: ResultadoDeCierre) -> None:
    """Actividades y sesiones que entraron en el cálculo."""
    actividades = ", ".join(a.titulo for a in resultado.actividades) or SIN_DATO
    sesiones = (
        ", ".join(hora_argentina(s.finalizada_en)[:10] for s in resultado.sesiones) or SIN_DATO
    )
    pdf.set_font(FAMILIA, "B", 9)
    pdf.cell(0, 6, "Actividades consideradas", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font(FAMILIA, "", 9)
    pdf.multi_cell(0, 4.6, f"Evaluaciones: {actividades}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.multi_cell(0, 4.6, f"Sesiones en vivo: {sesiones}", new_x=XPos.LMARGIN, new_y=YPos.NEXT)


def dibujar(resultado: ResultadoDeCierre, generado: str) -> bytes:
    """Genera el PDF completo. Función síncrona, pensada para un hilo aparte."""
    pdf = DocumentoPdf(f"Reporte {resultado.id} · Generado el {generado} (UTC-3)")
    pdf.set_title(f"Reporte de cierre — Comisión {resultado.encabezado.horario}")
    pdf.set_author("Cognión")
    pdf.add_page()
    _titulo(pdf, resultado)
    _cabecera(pdf, resultado)
    _explicacion(pdf, resultado)
    _tabla(pdf, resultado)
    _consideradas(pdf, resultado)
    return bytes(pdf.output())


class ReporteDeCierrePdfPortFpdf(ReporteDeCierrePdfPort):
    """Implementa `ReporteDeCierrePdfPort` con `fpdf2`, fuera del loop de eventos."""

    async def generar(self, resultado: ResultadoDeCierre, generado_en_local: str) -> bytes:
        """Dibuja el reporte en un hilo aparte y devuelve los bytes del PDF."""
        return await asyncio.to_thread(dibujar, resultado, generado_en_local)
