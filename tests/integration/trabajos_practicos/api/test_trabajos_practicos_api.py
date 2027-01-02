"""La API de trabajos prácticos contra la base: validaciones, permisos y respuestas."""

from __future__ import annotations

import uuid

import pytest

from src.shared.entities.tipo_perfil import TipoPerfil
from tests.integration.inc6._helpers import headers_de
from tests.integration.trabajos_practicos._api import RUTA, Catedra, limpiar, pedir

pytestmark = pytest.mark.historia("US-14.1.1")


@pytest.fixture
async def catedra():
    await limpiar()
    yield await Catedra.crear()
    await limpiar()


async def test_el_detalle_trae_la_materia_y_las_comisiones(catedra):
    comision = await catedra.comision("Lunes 8 h")

    trabajo = await catedra.trabajo(comision, entregas=1)

    assert trabajo["materia_id"] == catedra.materia_id
    assert trabajo["materia_nombre"].startswith("Ingeniería de Software")
    assert trabajo["aplicaciones"] == [
        {
            "comision_id": comision,
            "horario": "Lunes 8 h",
            "abierta": True,
            "entregas_anuladas": [],
        }
    ]
    assert trabajo["entregas"][0]["rubrica_fija"] is False


async def test_el_listado_por_comision_y_por_materia(catedra):
    con, sin = await catedra.comision("Con"), await catedra.comision("Sin")
    trabajo = await catedra.trabajo(con, entregas=2)
    resumen = {
        "id": trabajo["id"],
        "nombre": "TP integrador",
        "cantidad_entregas": 2,
        "comisiones_ids": [con],
    }

    assert (await catedra.pedir("GET", f"?comision_id={con}")).json() == [resumen]
    assert (await catedra.pedir("GET", f"?comision_id={sin}")).json() == []
    assert (await catedra.pedir("GET", f"?materia_id={catedra.materia_id}")).json() == [resumen]
    assert (await catedra.pedir("GET")).status_code == 422


async def test_cambiar_nombre_y_pesos(catedra):
    trabajo = await catedra.trabajo(await catedra.comision(), entregas=0)
    pesos = {"entregas": 50, "oral": 30, "material": 20}

    await catedra.pedir("PATCH", f"/{trabajo['id']}", nombre="Otro", pesos=pesos)

    visto = await catedra.ver(trabajo["id"])
    assert (visto["nombre"], visto["pesos"]) == ("Otro", pesos)


async def test_cambiar_solo_el_nombre_de_la_entrega_conserva_los_criterios(catedra):
    trabajo = await catedra.trabajo(await catedra.comision())
    entrega = trabajo["entregas"][1]
    textos = [c["texto"] for c in entrega["criterios"]]

    respuesta = await catedra.pedir(
        "PUT",
        f"/{trabajo['id']}/entregas/{entrega['id']}",
        nombre="Diseño detallado",
        consigna="Con diagramas",
        criterios=textos,
    )

    assert respuesta.status_code == 200
    assert (await catedra.ver(trabajo["id"]))["entregas"][1] == {
        **entrega,
        "nombre": "Diseño detallado",
        "consigna": "Con diagramas",
    }


@pytest.mark.parametrize(
    "cuerpo",
    [
        {"nombre": "x" * 201, "criterios": ["A"]},
        {"nombre": "Ok", "consigna": "x" * 2001, "criterios": ["A"]},
        {"nombre": "Ok", "criterios": ["x" * 501]},
        {"nombre": "Ok", "criterios": ["A", " "]},
        {"nombre": " ", "criterios": ["A"]},
    ],
    ids=["nombre-largo", "consigna-larga", "criterio-largo", "criterio-vacio", "sin-nombre"],
)
async def test_una_entrega_invalida_se_rechaza(catedra, cuerpo):
    trabajo = await catedra.trabajo(await catedra.comision(), entregas=0)

    respuesta = await catedra.pedir("POST", f"/{trabajo['id']}/entregas", **cuerpo)

    assert respuesta.status_code == 422
    assert (await catedra.ver(trabajo["id"]))["entregas"] == []


async def test_la_comision_con_trabajo_lo_dice_con_su_codigo(catedra):
    comision = await catedra.comision()
    await catedra.trabajo(comision, entregas=0)

    respuesta = await catedra.pedir("POST", comision_id=comision, nombre="Otro")

    assert respuesta.status_code == 409
    assert respuesta.json()["detail"]["codigo"] == "comision_con_trabajo"


async def test_lo_que_no_existe_da_404(catedra):
    comision, suelta = await catedra.comision(), await catedra.comision("Otra")
    trabajo = await catedra.trabajo(comision, entregas=1)
    entrega, base = trabajo["entregas"][0]["id"], f"/{trabajo['id']}"
    nada = str(uuid.uuid4())

    respuestas = [
        await catedra.pedir("GET", f"/{nada}"),
        await catedra.pedir("PUT", f"{base}/entregas/{nada}", nombre="X", criterios=["A"]),
        await catedra.pedir(
            "POST", f"{base}/aplicaciones/{suelta}/anulaciones", entrega_id=entrega
        ),
        await catedra.pedir("POST", f"{base}/aplicaciones/{comision}/anulaciones", entrega_id=nada),
    ]

    assert [r.status_code for r in respuestas] == [404] * 4


@pytest.mark.parametrize(
    ("metodo", "ruta", "cuerpo"),
    [
        ("GET", "?materia_id={materia}", None),
        ("GET", "?comision_id={comision}", None),
        ("POST", "", {"comision_id": "{comision}", "nombre": "TP"}),
        ("GET", "/{tp}", None),
        ("PATCH", "/{tp}", {"nombre": "Ajeno"}),
        ("POST", "/{tp}/entregas", {"nombre": "X", "criterios": ["A"]}),
        ("PUT", "/{tp}/entregas/{entrega}", {"nombre": "X", "criterios": ["A"]}),
        ("POST", "/{tp}/aplicaciones", {"comision_id": "{comision}"}),
        ("POST", "/{tp}/copias", {"comision_id": "{comision}"}),
        ("POST", "/{tp}/aplicaciones/{comision}/anulaciones", {"entrega_id": "{entrega}"}),
    ],
)
async def test_ninguna_operacion_admite_a_otros(catedra, metodo, ruta, cuerpo):
    """Un docente ajeno, un estudiante y un administrador reciben 403; sin sesión, 401."""
    comision = await catedra.comision()
    trabajo = await catedra.trabajo(comision, entregas=1)
    valores = {
        "materia": catedra.materia_id,
        "comision": comision,
        "tp": trabajo["id"],
        "entrega": trabajo["entregas"][0]["id"],
    }
    ruta = RUTA + ruta.format(**valores)
    if cuerpo:
        cuerpo = {k: v.format(**valores) if isinstance(v, str) else v for k, v in cuerpo.items()}

    for rol in (TipoPerfil.DOCENTE, TipoPerfil.ESTUDIANTE, TipoPerfil.ADMINISTRADOR):
        respuesta = await pedir(metodo, ruta, headers_de(uuid.uuid4(), rol), json=cuerpo)
        assert respuesta.status_code == 403, (rol, respuesta.text)
    assert (await pedir(metodo, ruta, {}, json=cuerpo)).status_code == 401
    assert await catedra.ver(trabajo["id"]) == trabajo
