"""El resumen de la comisión, su PDF y los pendientes, contra la API y la base."""

from __future__ import annotations

import io
import re
import uuid

import pytest
from pypdf import PdfReader

from src.shared.entities.tipo_perfil import TipoPerfil
from tests.integration.inc6._helpers import headers_de
from tests.integration.trabajos_practicos._api import RUTA, Aula, ejecutar, limpiar, pedir

pytestmark = pytest.mark.historia("US-14.3.2")


@pytest.fixture
async def aula():
    await limpiar()
    yield await Aula.crear()
    await limpiar()


def _rutas(aula):
    base = f"{RUTA}/{aula.trabajo['id']}/comisiones/{aula.comision}"
    return [
        f"{base}/resumen",
        f"{base}/resumen.pdf",
        f"{RUTA}/comisiones/{aula.comision}/pendientes",
    ]


async def test_el_resumen_completo(aula):
    await aula.completar_final(oral=8)

    visto = (await pedir("GET", _rutas(aula)[0], aula.yo)).json()

    assert visto.pop("emitido_en")
    assert visto.pop("materia_nombre").startswith("Ingeniería de Software")
    sin_cerrar = {"estado": "sin_cerrar", "nota": None}
    anulada = {"estado": "anulada", "nota": None}
    siete = {"estado": "cerrada", "nota": {"valor": "7.00", "nivel": "alcanzado"}}
    ana = {
        "id": aula.ana,
        "nombre": "Ana",
        "grupo_nombre": "Grupo 1",
        "entregas": "7.00",
        "oral": "8.00",
        "oral_oculto": False,
        "ausente": False,
        "material": "superado",
        "nota": 8,
        "nivel": "alcanzado",
        "cerrada": False,
    }
    vacio = dict.fromkeys(("entregas", "oral", "material", "nota", "nivel"))
    assert visto == {
        "horario": "Lunes 8 h",
        "trabajo_nombre": "TP integrador",
        "emitido_por": "docente",
        "totales": {
            "entregas_cerradas": 1,
            "entregas": 2,
            "promedio": "7.00",
            "finales_cerradas": 0,
            "grupos": 2,
        },
        "entregas": [
            {"id": aula.trabajo["entregas"][0]["id"], "nombre": "Propuesta", "anulada": True},
            {"id": aula.entrega, "nombre": "Diseño", "anulada": False},
        ],
        "grupos": [
            {
                "id": aula.grupo,
                "nombre": "Grupo 1",
                "casilleros": [anulada, siete],
                "promedio": "7.00",
            },
            {
                "id": aula.ajeno,
                "nombre": "Grupo 2",
                "casilleros": [anulada, sin_cerrar],
                "promedio": None,
            },
        ],
        "estudiantes": [
            ana,
            {**ana, **vacio, "id": aula.bruno, "nombre": "Bruno", "grupo_nombre": "Grupo 2"},
        ],
    }


async def test_el_pdf_trae_los_mismos_valores(aula):
    await aula.completar_final(oral=8)

    respuesta = await pedir("GET", _rutas(aula)[1], aula.yo)

    assert respuesta.status_code == 200
    assert respuesta.headers["content-type"] == "application/pdf"
    assert re.fullmatch(
        r'attachment; filename="resumen-trabajos-practicos-\d{4}-\d\d-\d\d\.pdf"',
        respuesta.headers["content-disposition"],
    )
    hoja = PdfReader(io.BytesIO(respuesta.content)).pages[0].extract_text()
    texto = re.sub(r"\s+", " ", hoja)
    assert "Grupo 1 anulada 7,00 7,00" in texto
    assert "Grupo 2 anulada sin cerrar —" in texto
    assert "Ana Grupo 1 7,00 8,00 Superado 8 · Alcanzado (sin cerrar)" in texto


async def test_los_pendientes(aula):
    await aula.completar_final(oral=8)

    respuesta = await pedir("GET", _rutas(aula)[2], aula.yo)

    assert respuesta.json() == [
        {"nombre": "Diseño", "grupos": 1},
        {"nombre": "Nota final", "grupos": 2},
    ]


async def test_con_la_comision_cerrada_siguen_disponibles(aula):
    await ejecutar("UPDATE comision SET cerrada = true WHERE id = :id", id=aula.comision)

    for ruta in _rutas(aula):
        assert (await pedir("GET", ruta, aula.yo)).status_code == 200


async def test_solo_para_docentes_de_la_comision(aula):
    estudiante = headers_de(uuid.UUID(aula.ana), TipoPerfil.ESTUDIANTE)
    otra = await aula.catedra.comision("Martes 8 h", mia=False)
    vecino = headers_de(
        uuid.UUID(await aula.catedra.otro_docente(otra, "Vecino")), TipoPerfil.DOCENTE
    )

    for ruta in _rutas(aula):
        assert (await pedir("GET", ruta, estudiante)).status_code == 403
        assert (await pedir("GET", ruta, vecino)).status_code == 403


async def test_una_comision_sin_trabajo_no_tiene_pendientes(aula):
    otra = await aula.catedra.comision("Martes 8 h")

    respuesta = await pedir("GET", f"{RUTA}/comisiones/{otra}/pendientes", aula.yo)

    assert (respuesta.status_code, respuesta.json()) == (200, [])
