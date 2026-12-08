"""`ReporteDeCierrePdfPortFpdf`: el PDF que se dibuja tiene el contenido de la foto (`US-MF-04b`)."""

from __future__ import annotations

import io
from dataclasses import replace
from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

import pytest
from pypdf import PdfReader

from src.analytics.entities.calculo.parametros import ParametrosDeCalculo
from src.analytics.entities.resultado_de_cierre import (
    ActividadConsiderada,
    EncabezadoDeCierre,
    FilaDeResultado,
    ResultadoDeCierre,
    SesionConsiderada,
)
from src.analytics.frameworks.adapters.reporte_de_cierre_pdf_port_fpdf import (
    ReporteDeCierrePdfPortFpdf,
)

pytestmark = pytest.mark.historia("US-MF-04b")

D = Decimal


def _resultado(filas: list[FilaDeResultado], sesiones: bool = True) -> ResultadoDeCierre:
    ahora = datetime(2026, 12, 3, 21, 42, tzinfo=UTC)
    return ResultadoDeCierre(
        id=uuid4(),
        comision_id=uuid4(),
        cerrada_en=ahora,
        politica_id="ponderada-v1",
        parametros=ParametrosDeCalculo(),
        calculado_en=ahora,
        encabezado=EncabezadoDeCierre("Ingeniería de Software", "Lunes 18:00", "Víctor Valotto"),
        actividades=(
            ActividadConsiderada(uuid4(), "Unidad 1"),
            ActividadConsiderada(uuid4(), "Integrador"),
        ),
        sesiones=(SesionConsiderada(uuid4(), ahora),) if sesiones else (),
        filas=tuple(filas),
    )


def _fila(nombre: str, evaluaciones, en_vivo, final) -> FilaDeResultado:
    return FilaDeResultado(uuid4(), nombre, evaluaciones, en_vivo, final)


async def _leer(resultado: ResultadoDeCierre) -> tuple[bytes, PdfReader, str]:
    contenido = await ReporteDeCierrePdfPortFpdf().generar(resultado, "07/12/2026 10:15")
    lector = PdfReader(io.BytesIO(contenido))
    return (
        contenido,
        lector,
        "\n".join(_normalizado(pagina.extract_text()) for pagina in lector.pages),
    )


def _normalizado(texto: str) -> str:
    """El PDF justifica los párrafos con espacios dobles; se comparan con un solo espacio."""
    return " ".join(texto.split())


async def test_genera_un_pdf_con_la_cabecera_el_metodo_y_la_tabla() -> None:
    contenido, lector, texto = await _leer(
        _resultado(
            [
                _fila("Acosta, María Ñandú", D("8.3"), D("10.0"), D("9.2")),
                _fila("Benítez, Lucas", D("6.0"), None, D("6.0")),
            ]
        )
    )

    assert contenido.startswith(b"%PDF")
    assert len(lector.pages) == 1
    for esperado in (
        "Ingeniería de Software",
        "Lunes 18:00",
        "Víctor Valotto",
        "03/12/2026 18:42",
        "ponderada-v1",
        "50 %",
        "Cómo se calculó",
        "Acosta, María Ñandú",
        "8,3",
        "9,2",
        "Benítez, Lucas",
        "Unidad 1",
        "Integrador",
        "Generado el 07/12/2026 10:15",
        "Página 1 de 1",
    ):
        assert esperado in texto, esperado


async def test_un_componente_inexistente_se_muestra_con_guion() -> None:
    _, _, texto = await _leer(_resultado([_fila("Echeverría, Ana", D("7.0"), None, D("7.0"))]))

    assert "—" in texto


async def test_sin_sesiones_ni_actividades_el_documento_igual_se_genera() -> None:
    resultado = _resultado([_fila("Ana", None, None, None)], sesiones=False)

    contenido, _, texto = await _leer(resultado)

    assert contenido.startswith(b"%PDF")
    assert "Sesiones en vivo: —" in texto


async def test_una_comision_grande_pagina_y_repite_el_encabezado_de_la_tabla() -> None:
    filas = [_fila(f"Estudiante {n:03d}", D("5.0"), D("5.0"), D("5.0")) for n in range(120)]

    _, lector, texto = await _leer(_resultado(filas))

    assert len(lector.pages) > 1
    encabezado = "Estudiante Evaluaciones En vivo Final"
    assert all(encabezado in _normalizado(pagina.extract_text()) for pagina in lector.pages[:-1])
    assert f"Página {len(lector.pages)} de {len(lector.pages)}" in texto
    assert "Estudiante 119" in texto


@pytest.mark.historia("US-MF-04c")
async def test_el_metodo_dice_los_parametros_usados() -> None:
    resultado = replace(
        _resultado([_fila("Ana", None, D("10.0"), D("10.0"))]),
        parametros=ParametrosDeCalculo(D("0.7"), False),
    )

    _, _, texto = await _leer(resultado)

    assert "evaluaciones 70 % y en vivo 30 %" in texto
    assert "evaluación no realizada: se excluye" in texto
    assert "una actividad no realizada no se promedia" in texto
