"""Dibuja el resumen de la comisión en PDF con `fpdf2` (`US-14.3.2`, `ADR-037`).

Recibe lo mismo que se muestra en la pantalla y no decide contenido. Corre en un hilo aparte para
no frenar el loop de eventos (`IM-05`). La fuente y el pie comunes viven en
`shared/frameworks/pdf/`.
"""

from __future__ import annotations

import asyncio
from collections.abc import Iterable, Sequence
from decimal import Decimal

from fpdf.enums import XPos, YPos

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
from src.trabajos_practicos.interface_adapters.presenters.resumen_presenter import (
    CasilleroSalida,
    EstudianteDelResumenSalida,
    ResumenSalida,
)

_ANCHO_ETIQUETA = 32
_ANCHO_GRUPO = 22
_ANCHO_PROMEDIO = 18
_ANCHOS_DE_ESTUDIANTES = (50, 20, 18, 20, 24, 38)
_ESTADOS = {"sin_cerrar": "sin cerrar", "en_revision": "en revisión", "anulada": "anulada"}


async def generar_resumen(resumen: ResumenSalida) -> bytes:
    """Arma el PDF en un hilo aparte."""
    return await asyncio.to_thread(dibujar, resumen)


def nombre_de_archivo(resumen: ResumenSalida) -> str:
    """El nombre para guardarlo: la fecha, sin datos de la comisión ni de los estudiantes."""
    dia, mes, anio = hora_argentina(resumen.emitido_en)[:10].split("/")
    return f"resumen-trabajos-practicos-{anio}-{mes}-{dia}.pdf"


def dibujar(resumen: ResumenSalida) -> bytes:
    """Genera el PDF completo. Función síncrona, pensada para un hilo aparte."""
    emitido = hora_argentina(resumen.emitido_en)
    pdf = DocumentoPdf(f"{resumen.horario} · Emitido el {emitido} (UTC-3)")
    pdf.set_title("Resumen del trabajo práctico")
    pdf.set_author("Cognión")
    pdf.add_page()
    _encabezado(pdf, resumen)
    _seccion(pdf, "Entregas por grupo")
    _entregas(pdf, resumen)
    _seccion(pdf, "Nota final por estudiante")
    _estudiantes(pdf, resumen)
    return bytes(pdf.output())


def _encabezado(pdf: DocumentoPdf, resumen: ResumenSalida) -> None:
    """Marca, título y datos de la comisión."""
    totales = resumen.totales
    _renglon(pdf, "Cognión", 11, AZUL)
    _renglon(pdf, "Resumen del trabajo práctico", 16, TEXTO)
    pdf.ln(2)
    pdf.set_draw_color(*LINEA)
    pdf.line(MARGEN, pdf.get_y(), pdf.w - MARGEN, pdf.get_y())
    pdf.ln(3)
    for etiqueta, valor in (
        ("Materia", resumen.materia_nombre),
        ("Comisión", resumen.horario),
        ("Trabajo práctico", resumen.trabajo_nombre),
        ("Emitido", f"{hora_argentina(resumen.emitido_en)} por {resumen.emitido_por}"),
        (
            "Entregas",
            f"{totales.entregas_cerradas} de {totales.entregas} cerradas · "
            f"promedio {_numero(totales.promedio)}",
        ),
        ("Notas finales", f"{totales.finales_cerradas} de {totales.grupos} grupos cerradas"),
    ):
        pdf.set_font(FAMILIA, "", 9.5)
        pdf.set_text_color(*GRIS)
        pdf.cell(_ANCHO_ETIQUETA, ALTO_LINEA, etiqueta, new_x=XPos.RIGHT, new_y=YPos.TOP)
        pdf.set_text_color(*TEXTO)
        pdf.multi_cell(0, ALTO_LINEA, valor, new_x=XPos.LMARGIN, new_y=YPos.NEXT)


def _entregas(pdf: DocumentoPdf, resumen: ResumenSalida) -> None:
    """Un renglón por grupo y una columna por entrega, con su nombre al pie."""
    cantidad = len(resumen.entregas)
    libre = pdf.epw - _ANCHO_GRUPO - _ANCHO_PROMEDIO
    anchos = (_ANCHO_GRUPO, *(libre / cantidad for _ in range(cantidad)), _ANCHO_PROMEDIO)
    titulos = ("Grupo", *(f"E{i}" for i in range(1, cantidad + 1)), "Prom.")
    _tabla(
        pdf,
        anchos,
        titulos,
        (
            (grupo.nombre, *map(_casillero, grupo.casilleros), _numero(grupo.promedio))
            for grupo in resumen.grupos
        ),
    )
    pdf.ln(1)
    nombres = (
        f"E{i}: {entrega.nombre}{' (anulada)' if entrega.anulada else ''}"
        for i, entrega in enumerate(resumen.entregas, 1)
    )
    _nota(pdf, f"{' · '.join(nombres)}\nEl promedio cuenta solo las entregas cerradas.")


def _estudiantes(pdf: DocumentoPdf, resumen: ResumenSalida) -> None:
    """Un renglón por estudiante: de dónde sale su nota final."""
    titulos = ("Estudiante", "Grupo", "Entregas", "Oral", "Material", "Final")
    _tabla(pdf, _ANCHOS_DE_ESTUDIANTES, titulos, map(_estudiante, resumen.estudiantes))
    pdf.ln(1)
    _nota(pdf, "Una nota «sin cerrar» puede cambiar. «Cargado»: falta la nota de quien lo emitió.")


def _estudiante(estudiante: EstudianteDelResumenSalida) -> tuple[str, ...]:
    """Las celdas de un estudiante."""
    oral = "cargado" if estudiante.oral_oculto else _numero(estudiante.oral)
    if estudiante.nota is None or estudiante.nivel is None:
        final = "pendiente"
    else:
        final = f"{estudiante.nota} · {estudiante.nivel.capitalize()}"
        final += "" if estudiante.cerrada else " (sin cerrar)"
    return (
        estudiante.nombre,
        estudiante.grupo_nombre,
        _numero(estudiante.entregas),
        "ausente" if estudiante.ausente else oral,
        (estudiante.material or SIN_DATO).capitalize(),
        final,
    )


def _casillero(casillero: CasilleroSalida) -> str:
    """La nota, o en qué está la entrega."""
    if casillero.nota is None:
        return _ESTADOS[casillero.estado]
    return _numero(casillero.nota.valor)


def _tabla(
    pdf: DocumentoPdf,
    anchos: Sequence[float],
    titulos: Sequence[str],
    filas: Iterable[Sequence[str]],
) -> None:
    """Una tabla con el encabezado repetido en cada hoja y sin renglones cortados."""
    pdf.set_font(FAMILIA, "", 8.5)
    pdf.set_text_color(*TEXTO)
    with pdf.table(
        col_widths=tuple(anchos),
        text_align=("LEFT", *("CENTER" for _ in titulos[1:])),
        line_height=5.2,
        borders_layout="HORIZONTAL_LINES",
    ) as tabla:
        for fila in (titulos, *filas):
            renglon = tabla.row()
            for celda in fila:
                renglon.cell(celda)


def _seccion(pdf: DocumentoPdf, titulo: str) -> None:
    """El título de una tabla."""
    pdf.ln(5)
    _renglon(pdf, titulo, 11, TEXTO)
    pdf.ln(1)


def _renglon(pdf: DocumentoPdf, texto: str, cuerpo: float, color: tuple[int, int, int]) -> None:
    """Un renglón en negrita."""
    pdf.set_font(FAMILIA, "B", cuerpo)
    pdf.set_text_color(*color)
    pdf.cell(0, cuerpo * 0.55, texto, new_x=XPos.LMARGIN, new_y=YPos.NEXT)


def _nota(pdf: DocumentoPdf, texto: str) -> None:
    """Una aclaración en letra chica."""
    pdf.set_font(FAMILIA, "", 8)
    pdf.set_text_color(*GRIS)
    pdf.multi_cell(0, 4.4, texto, new_x=XPos.LMARGIN, new_y=YPos.NEXT)


def _numero(valor: Decimal | None) -> str:
    """Con coma; «—» si no hay."""
    return SIN_DATO if valor is None else str(valor).replace(".", ",")
