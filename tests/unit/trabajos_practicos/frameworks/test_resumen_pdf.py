"""El PDF del resumen: lo mismo que la pantalla, con lo que no está cerrado a la vista."""

import io
import re
from datetime import UTC, datetime
from decimal import Decimal
from uuid import uuid4

import pytest
from pypdf import PdfReader

from src.trabajos_practicos.frameworks.resumen_pdf import generar_resumen, nombre_de_archivo
from src.trabajos_practicos.interface_adapters.presenters.notas_presenter import NotaSalida
from src.trabajos_practicos.interface_adapters.presenters.resumen_presenter import (
    CasilleroSalida,
    EntregaDelResumenSalida,
    EstudianteDelResumenSalida,
    GrupoDelResumenSalida,
    ResumenSalida,
    TotalesSalida,
)

pytestmark = pytest.mark.historia("US-14.3.2")

COLUMNAS = ["Estudiante", "Grupo", "Entregas", "Oral", "Material", "Final"]


def _estudiante(nombre="Ana Ñandú", **cambios):
    datos = {
        "grupo_nombre": "Grupo 1",
        "entregas": Decimal("7.75"),
        "oral": Decimal("8.00"),
        "oral_oculto": False,
        "ausente": False,
        "material": "superado",
        "nota": 8,
        "nivel": "alcanzado",
        "cerrada": True,
    }
    return EstudianteDelResumenSalida(uuid4(), nombre, **(datos | cambios))


def _resumen(estudiantes):
    casilleros = [
        CasilleroSalida("cerrada", NotaSalida(Decimal("7.75"), "alcanzado")),
        CasilleroSalida("sin_cerrar", None),
        CasilleroSalida("en_revision", None),
        CasilleroSalida("anulada", None),
    ]
    nombres = ["Propuesta", "Planificación", "Diseño", "Cierre"]
    return ResumenSalida(
        materia_nombre="Gestión de Proyectos",
        horario="Jueves 16:00",
        trabajo_nombre="TP integrador",
        emitido_por="Laura Paz",
        emitido_en=datetime(2026, 11, 11, 1, 30, tzinfo=UTC),
        totales=TotalesSalida(1, 3, Decimal("7.75"), 0, 1),
        entregas=[EntregaDelResumenSalida(uuid4(), n, n == "Cierre") for n in nombres],
        grupos=[GrupoDelResumenSalida(uuid4(), "Grupo 1", casilleros, Decimal("7.75"))],
        estudiantes=estudiantes,
    )


async def _leer(resumen):
    lector = PdfReader(io.BytesIO(await generar_resumen(resumen)))
    return [re.sub(r"\s+", " ", pagina.extract_text()) for pagina in lector.pages]


async def test_trae_el_encabezado_y_marca_lo_que_no_esta_cerrado():
    (hoja,) = await _leer(
        _resumen(
            [
                _estudiante(),
                _estudiante("Bruno", cerrada=False),
                _estudiante("Carla", oral=None, material=None, nota=None, nivel=None),
                _estudiante("Dora", oral=None, oral_oculto=True, nota=None, nivel=None),
                _estudiante("Elena", oral=None, ausente=True, nota=4, nivel="insuficiente"),
            ]
        )
    )

    for esperado in (
        "Gestión de Proyectos",
        "Jueves 16:00",
        "TP integrador",
        "10/11/2026 22:30 por Laura Paz",
        "1 de 3 cerradas · promedio 7,75",
        "0 de 1 grupos cerradas",
        "Grupo E1 E2 E3 E4 Prom.",
        "Grupo 1 7,75 sin cerrar en revisión anulada 7,75",
        "E4: Cierre (anulada)",
        "Ana Ñandú Grupo 1 7,75 8,00 Superado 8 · Alcanzado Bruno",
        "Bruno Grupo 1 7,75 8,00 Superado 8 · Alcanzado (sin cerrar)",
        "Carla Grupo 1 7,75 — — pendiente",
        "Dora Grupo 1 7,75 cargado Superado pendiente",
        "Elena Grupo 1 7,75 ausente Superado 4 · Insuficiente",
    ):
        assert esperado in hoja


async def test_60_estudiantes_repiten_el_encabezado_y_no_cortan_renglones():
    largo = "María de los Ángeles Fernández Etcheverry"
    nombres = [f"{largo} {i:02}" for i in range(60)]

    hojas = await _leer(_resumen([_estudiante(nombre) for nombre in nombres]))

    assert len(hojas) > 1
    con_estudiantes = [hoja for hoja in hojas if largo in hoja]
    for hoja in con_estudiantes:
        assert " ".join(COLUMNAS) in hoja
    renglon = "Grupo 1 7,75 8,00 Superado 8 · Alcanzado"
    enteros = sum(len(re.findall(rf"Etcheverry \d\d {renglon}", hoja)) for hoja in hojas)
    assert enteros == 60


async def test_sin_entregas_ni_grupos_tambien_se_puede_emitir():
    vacio = ResumenSalida(
        **{
            **vars(_resumen([])),
            "totales": TotalesSalida(0, 0, None, 0, 0),
            "entregas": [],
            "grupos": [],
        }
    )

    (hoja,) = await _leer(vacio)

    assert "0 de 0 cerradas · promedio —" in hoja


def test_el_nombre_del_archivo_es_la_fecha_argentina():
    assert nombre_de_archivo(_resumen([])) == "resumen-trabajos-practicos-2026-11-10.pdf"
