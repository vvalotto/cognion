"""La API de la nota final contra la base: respuesta completa, permisos y datos inválidos."""

from __future__ import annotations

import asyncio
import uuid

import pytest

from src.shared.entities.tipo_perfil import TipoPerfil
from tests.integration.inc6._helpers import headers_de
from tests.integration.trabajos_practicos._api import RUTA, Aula, ejecutar, limpiar, pedir

pytestmark = pytest.mark.historia("US-14.3.1")


@pytest.fixture
async def aula():
    await limpiar()
    yield await Aula.crear()
    await limpiar()


async def test_la_final_completa(aula):
    await aula.cargar("PUT", f"/orales/{aula.ana}", {"nota": 7}, quien=aula.laura)
    visto = await aula.completar_final(oral=8)

    historial = visto.pop("historial")
    assert [(c["hecho"], c["docente"], c["estudiante"], c["nuevo"]) for c in historial] == [
        ("oral_puesto", "Laura", "Ana", "7"),
        ("material_evaluado", "docente", None, "superado"),
        ("oral_puesto", "docente", "Ana", "8"),
    ]
    assert visto == {
        "grupo_id": aula.grupo,
        "grupo_nombre": "Grupo 1",
        "estado": "lista_para_cerrar",
        "me_toca": True,
        "material": "superado",
        "cerrada_por": None,
        "estudiantes": [
            {
                "id": aula.ana,
                "nombre": "Ana",
                "ausente": False,
                "mi_oral": 8,
                "otros_orales": [{"docente_id": aula.laura_id, "nombre": "Laura", "nota": 7}],
                "falta": [],
                "nota": {
                    "valor": 7,
                    "nivel": "alcanzado",
                    "calculo": {
                        "entregas": "4.90",
                        "oral": "1.50",
                        "material": "1.00",
                        "total": "7.40",
                    },
                },
                "nota_oculta": False,
            }
        ],
    }


@pytest.mark.parametrize("nota", [0, 11, 7.5, "8", None, True])
async def test_el_oral_es_un_entero_de_1_a_10(aula, nota):
    respuesta = await aula.final("PUT", f"/orales/{aula.ana}", {"nota": nota})

    assert respuesta.status_code == 422


async def test_un_valor_de_material_desconocido_no_entra(aula):
    assert (await aula.final("PUT", "/material", {"valor": "regular"})).status_code == 422


async def test_el_oral_de_quien_no_integra_el_grupo_es_404(aula):
    for metodo, ruta, cuerpo in (
        ("PUT", f"/orales/{aula.bruno}", {"nota": 8}),
        ("PUT", f"/ausencias/{aula.carla}", None),
        ("DELETE", f"/ausencias/{uuid.uuid4()}", None),
    ):
        assert (await aula.final(metodo, ruta, cuerpo)).status_code == 404


async def test_solo_docentes_de_la_comision(aula):
    estudiante = headers_de(uuid.UUID(aula.ana), TipoPerfil.ESTUDIANTE)
    tablero = f"{RUTA}/{aula.trabajo['id']}/comisiones/{aula.comision}/final/tablero"
    otra = headers_de(uuid.uuid4(), TipoPerfil.DOCENTE)

    for quien in (estudiante, otra):
        assert (await aula.final(quien=quien)).status_code == 403
        assert (await pedir("GET", tablero, quien)).status_code == 403
    assert (await aula.final(grupo=str(uuid.uuid4()))).status_code == 404


async def test_la_consulta_sin_lo_ajeno_en_ninguna_parte_del_cuerpo(aula):
    """Ni el valor ni el cálculo: se mira la respuesta entera."""
    await aula.completar_final(oral=9)

    visto = (await aula.final(quien=aula.laura)).json()

    ana = visto["estudiantes"][0]
    assert ana["otros_orales"] == [{"docente_id": aula.mi_id, "nombre": "docente", "nota": None}]
    assert (ana["nota"], ana["nota_oculta"]) == (None, True)
    assert "oral_puesto" not in str(visto) and "'9'" not in str(visto)


async def test_el_tablero_de_la_final(aula):
    await aula.completar_final()
    assert (await aula.cerrar_final(ana=8)).status_code == 200

    ruta = f"{RUTA}/{aula.trabajo['id']}/comisiones/{aula.comision}/final/tablero"
    grupos = (await pedir("GET", ruta, aula.yo)).json()

    assert grupos == [
        {
            "id": aula.grupo,
            "nombre": "Grupo 1",
            "integrantes": [{"id": aula.ana, "nombre": "Ana"}],
            "me_toca": True,
            "estado": "cerrada",
            "pendientes": 0,
        },
        {
            "id": aula.ajeno,
            "nombre": "Grupo 2",
            "integrantes": [{"id": aula.bruno, "nombre": "Bruno"}],
            "me_toca": False,
            "estado": "con_pendientes",
            "pendientes": 1,
        },
    ]


async def test_cerrar_y_cambiar_un_oral_a_la_vez_no_dejan_una_nota_vieja(aula):
    """O el cambio entra antes y el cierre avisa, o el cierre entra antes y el cambio se rechaza."""
    for _ in range(5):
        await ejecutar("DELETE FROM trabajo_practico_final_historial")
        for tabla in ("oral", "estudiante"):
            await ejecutar(f"DELETE FROM trabajo_practico_final_{tabla}")
        await ejecutar("UPDATE trabajo_practico_final SET estado = 'en_curso'")
        if not (await aula.final()).json()["material"]:
            await aula.completar_final()
        await aula.cargar("PUT", f"/orales/{aula.ana}", {"nota": 8})

        cierre, cambio = await asyncio.gather(
            aula.cerrar_final(ana=8), aula.final("PUT", f"/orales/{aula.ana}", {"nota": 1})
        )

        assert sorted((cierre.status_code, cambio.status_code)) == [200, 409]
        ana = (await aula.final()).json()["estudiantes"][0]
        assert ana["nota"]["valor"] == (8 if cierre.status_code == 200 else 6)
