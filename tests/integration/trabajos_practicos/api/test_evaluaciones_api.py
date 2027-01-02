"""La API para evaluar contra la base: respuesta completa, errores y permisos."""

from __future__ import annotations

import uuid

import pytest

from src.shared.entities.tipo_perfil import TipoPerfil
from tests.integration.inc6._helpers import headers_de
from tests.integration.trabajos_practicos._api import Aula, limpiar, pedir

pytestmark = pytest.mark.historia("US-14.2.1")


@pytest.fixture
async def aula():
    await limpiar()
    yield await Aula.crear()
    await limpiar()


async def test_la_evaluacion_completa(aula):
    cohesion, acoplamiento = aula.criterios.values()
    await aula.evaluar("PUT", f"/criterios/{cohesion}", {"valor": "superado"})

    anotada = await aula.evaluar("PUT", "/observacion", {"texto": "Bien"})

    assert anotada.status_code == 200
    assert anotada.json() == {
        "grupo_id": aula.grupo,
        "grupo_nombre": "Grupo 1",
        "integrantes": [{"id": aula.ana, "nombre": "Ana"}],
        "entrega_id": aula.entrega,
        "entrega_nombre": "Diseño",
        "criterios": [
            {"id": cohesion, "texto": "Cohesión", "valor": "superado"},
            {"id": acoplamiento, "texto": "Acoplamiento", "valor": None},
        ],
        "observacion": "Bien",
        "confirmada": False,
        "otros_docentes": [{"id": aula.laura_id, "nombre": "Laura", "confirmo": False}],
    }
    assert (await aula.evaluar("GET")).json() == anotada.json()


async def test_el_tablero_completo(aula):
    visto = (await pedir("GET", aula.ruta_tablero, aula.yo)).json()

    assert visto["entrega_id"] == aula.entrega
    assert [(g["nombre"], g["me_toca"], g["estado"]) for g in visto["grupos"]] == [
        ("Grupo 1", True, "sin_empezar"),
        ("Grupo 2", False, "sin_evaluar"),
    ]
    assert visto["grupos"][1] == {
        "id": aula.ajeno,
        "nombre": "Grupo 2",
        "integrantes": [{"id": aula.bruno, "nombre": "Bruno"}],
        "docentes": [{"id": aula.laura_id, "nombre": "Laura", "confirmo": False}],
        "me_toca": False,
        "estado": "sin_evaluar",
        "confirme": False,
        "criterios_marcados": 0,
        "nota": None,
    }


async def test_datos_invalidos_y_recursos_que_no_existen(aula):
    criterio = f"/criterios/{aula.criterios['Cohesión']}"

    assert (await aula.evaluar("PUT", criterio, {"valor": "genial"})).status_code == 422
    largo = {"texto": "x" * 2001}
    assert (await aula.evaluar("PUT", "/observacion", largo)).status_code == 422
    assert (await aula.evaluar("GET", grupo=str(uuid.uuid4()))).status_code == 404
    sin_entrega = f"/grupos/{aula.grupo}/entregas/{uuid.uuid4()}/evaluacion"
    assert (await pedir("GET", sin_entrega, aula.yo)).status_code == 404


async def test_un_docente_de_otra_comision_no_entra(aula):
    otra = await aula.catedra.comision("Martes")
    intruso = headers_de(
        uuid.UUID(await aula.catedra.otro_docente(otra, "Intruso")), TipoPerfil.DOCENTE
    )

    assert (await aula.evaluar("GET", quien=intruso)).status_code == 403
    assert (await pedir("GET", aula.ruta_tablero, intruso)).status_code == 403


async def test_cambiar_solo_el_nombre_de_la_entrega_conserva_lo_marcado(aula):
    await aula.marcar_todo("alcanzado")
    cuerpo = {"nombre": "Otro nombre", "consigna": "", "criterios": list(aula.criterios)}
    ruta = f"/trabajos-practicos/{aula.trabajo['id']}/entregas/{aula.entrega}"

    assert (await pedir("PUT", ruta, aula.yo, json=cuerpo)).status_code == 200

    visto = (await aula.evaluar("GET")).json()
    assert visto["entrega_nombre"] == "Otro nombre"
    assert {c["valor"] for c in visto["criterios"]} == {"alcanzado"}


async def test_los_grupos_avisan_que_la_evaluacion_empezo(aula):
    assert not (await pedir("GET", aula.ruta_grupos, aula.yo)).json()["evaluacion_empezada"]

    await aula.marcar_todo("alcanzado")
    assert not (await pedir("GET", aula.ruta_grupos, aula.yo)).json()["evaluacion_empezada"]
    await aula.evaluar("POST", "/confirmacion")

    assert (await pedir("GET", aula.ruta_grupos, aula.yo)).json()["evaluacion_empezada"]
