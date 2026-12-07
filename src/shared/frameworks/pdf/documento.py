"""Página A4 común a los documentos PDF de Cognión (`ADR-037`).

Pone la fuente incrustada (DejaVu Sans, licencia libre; las fuentes estándar de PDF no cubren más
que
Latin-1), los márgenes y el pie de cada hoja con identificador, hora de generación y numeración.
Quien dibuja un documento concreto (la constancia, el reporte de cierre) vive en el `frameworks/` de
su contexto.
"""

from __future__ import annotations

from pathlib import Path

from fpdf import FPDF
from fpdf.enums import XPos, YPos

FUENTES = Path(__file__).parent / "fuentes"
FAMILIA = "DejaVu"
AZUL = (29, 117, 181)
GRIS = (112, 112, 112)
LINEA = (201, 209, 215)
VERDE = (47, 125, 80)
ROJO = (220, 38, 38)
TEXTO = (43, 43, 43)
MARGEN = 20
ALTO_LINEA = 5.2


class DocumentoPdf(FPDF):
    """Página A4 con el pie de cada hoja: identificador, hora de generación y numeración."""

    def __init__(self, pie: str) -> None:
        """Arma el documento con el texto del pie y la fuente incrustada."""
        super().__init__(format="A4", unit="mm")
        self._pie = pie
        self.set_margins(MARGEN, 18, MARGEN)
        self.set_auto_page_break(auto=True, margin=22)
        self.add_font(FAMILIA, "", str(FUENTES / "DejaVuSans.ttf"))
        self.add_font(FAMILIA, "B", str(FUENTES / "DejaVuSans-Bold.ttf"))
        self.alias_nb_pages()

    def footer(self) -> None:
        """Dibuja la línea y el pie de la hoja actual."""
        self.set_y(-16)
        self.set_draw_color(*LINEA)
        self.line(MARGEN, self.get_y(), self.w - MARGEN, self.get_y())
        self.set_font(FAMILIA, "", 7.5)
        self.set_text_color(*GRIS)
        self.cell(self.epw - 25, 6, self._pie, new_x=XPos.RIGHT, new_y=YPos.TOP)
        self.cell(25, 6, f"Página {self.page_no()} de {{nb}}", align="R")


def alto_de(pdf: FPDF, ancho: float, texto: str) -> float:
    """Alto que ocuparía `texto` con la fuente actual, sin dibujarlo."""
    lineas = pdf.multi_cell(ancho, ALTO_LINEA, texto, dry_run=True, output="LINES")
    assert isinstance(lineas, list)
    return len(lineas) * ALTO_LINEA
