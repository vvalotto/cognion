"""La API de los grupos contra la base: respuestas, errores y permisos."""

from __future__ import annotations

import uuid

import pytest

from src.shared.entities.tipo_perfil import TipoPerfil
from tests.integration.inc6._helpers import headers_de
from tests.integration.trabajos_practicos._api import Catedra, limpiar, pedir

pytestmark = pytest.mark.historia("US-14.1.2")


class Aula:
    """Un trabajo práctico en una comisión con tres estudiantes y dos docentes."""

    @staticmethod
    async def crear():
        aula = Aula()
        aula.catedra = await Catedra.crear()
        aula.comision = await aula.catedra.comision()
        aula.trabajo = await aula.catedra.trabajo(aula.comision, entregas=2)
        aula.entrega = aula.trabajo["entregas"][0]["id"]
        aula.ana, aula.bruno, aula.carla = [
            await aula.catedra.estudiante(aula.comision, n) for n in ("Ana", "Bruno", "Carla")
        ]
        aula.otra = await aula.catedra.otro_docente(aula.comision)
        aula.ruta = f"/trabajos-practicos/{aula.trabajo['id']}/comisiones/{aula.comision}/grupos"
        return aula

    async def pedir(self, metodo, ruta, cuerpo=None, headers=None):
        return await pedir(metodo, ruta, headers or self.catedra.docente, json=cuerpo)

    async def armar(self, *estudiantes):
        respuesta = await self.pedir("POST", self.ruta, {"estudiantes_ids": list(estudiantes)})
        assert respuesta.status_code == 201, respuesta.text
        return respuesta.json()["grupos"][-1]


@pytest.fixture
async def aula():
    await limpiar()
    yield await Aula.crear()
    await limpiar()


async def test_la_respuesta_completa(aula):
    grupo = await aula.armar(aula.bruno, aula.ana)
    await aula.pedir("PUT", f"/grupos/{grupo['id']}/docentes", {"docentes_ids": [aula.otra]})
    ruta = f"/grupos/{grupo['id']}/entregas/{aula.entrega}/docentes"
    yo, otra = (
        {"id": str(aula.catedra.docente_id), "nombre": "docente"},
        {"id": aula.otra, "nombre": "Otra Docente"},
    )

    cambio = await aula.pedir("PUT", ruta, {"docentes_ids": [yo["id"]]})

    assert cambio.status_code == 200
    visto = (await aula.pedir("GET", aula.ruta)).json()
    assert cambio.json() == visto
    assert sorted(visto.pop("docentes"), key=lambda d: d["nombre"]) == [otra, yo]
    assert visto == {
        "grupos": [
            {
                "id": grupo["id"],
                "nombre": "Grupo 1",
                "integrantes": [
                    {"id": aula.ana, "nombre": "Ana"},
                    {"id": aula.bruno, "nombre": "Bruno"},
                ],
                "docentes": [otra],
                "cambios_por_entrega": [{"entrega_id": aula.entrega, "docentes": [yo]}],
            }
        ],
        "sin_grupo": [{"id": aula.carla, "nombre": "Carla"}],
        "evaluacion_empezada": False,
    }
    quitado = await aula.pedir("DELETE", ruta)
    assert quitado.json()["grupos"][0]["cambios_por_entrega"] == []


async def test_los_grupos_son_de_cada_comision(aula):
    """El mismo trabajo en otra comisión empieza sus propios grupos desde el 1."""
    await aula.armar(aula.ana)
    otra = await aula.catedra.comision("Martes 8 h")
    await aula.catedra.pedir("POST", f"/{aula.trabajo['id']}/aplicaciones", comision_id=otra)
    diego = await aula.catedra.estudiante(otra, "Diego")
    ruta = aula.ruta.replace(aula.comision, otra)

    armado = await aula.pedir("POST", ruta, {"estudiantes_ids": [diego]})

    assert [g["nombre"] for g in armado.json()["grupos"]] == ["Grupo 1"]
    assert armado.json()["sin_grupo"] == []


async def test_lo_que_no_existe_da_404(aula):
    grupo, nada = await aula.armar(aula.ana), str(uuid.uuid4())
    sin_trabajo = await aula.catedra.comision("Sin trabajo")

    respuestas = [
        await aula.pedir("GET", aula.ruta.replace(aula.trabajo["id"], nada)),
        await aula.pedir("GET", aula.ruta.replace(aula.comision, sin_trabajo)),
        await aula.pedir("PUT", f"/grupos/{nada}/docentes", {"docentes_ids": []}),
        await aula.pedir(
            "POST",
            f"/grupos/{grupo['id']}/cambios-de-grupo",
            {"estudiante_id": aula.ana, "grupo_destino_id": nada},
        ),
    ]

    assert [r.status_code for r in respuestas] == [404] * 4


@pytest.mark.parametrize(
    ("metodo", "ruta", "cuerpo"),
    [
        ("GET", "{grupos}", None),
        ("POST", "{grupos}", {"estudiantes_ids": []}),
        ("POST", "/grupos/{grupo}/integrantes", {"estudiantes_ids": []}),
        (
            "POST",
            "/grupos/{grupo}/cambios-de-grupo",
            {"estudiante_id": str(uuid.uuid4()), "grupo_destino_id": str(uuid.uuid4())},
        ),
        ("PUT", "/grupos/{grupo}/docentes", {"docentes_ids": []}),
        ("PUT", "/grupos/{grupo}/entregas/{entrega}/docentes", {"docentes_ids": []}),
        ("DELETE", "/grupos/{grupo}/entregas/{entrega}/docentes", None),
    ],
)
async def test_ninguna_operacion_admite_a_otros(aula, metodo, ruta, cuerpo):
    """Ni un docente ajeno, ni uno de otra comisión de la materia, ni otro rol; sin sesión, 401."""
    grupo = await aula.armar(aula.ana)
    ruta = ruta.format(grupos=aula.ruta, grupo=grupo["id"], entrega=aula.entrega)
    vecina = await aula.catedra.comision("De otro", mia=False)
    vecino = uuid.UUID(await aula.catedra.otro_docente(vecina))
    antes = (await aula.pedir("GET", aula.ruta)).json()

    ajenos = [(vecino, TipoPerfil.DOCENTE)] + [
        (uuid.uuid4(), rol)
        for rol in (TipoPerfil.DOCENTE, TipoPerfil.ESTUDIANTE, TipoPerfil.ADMINISTRADOR)
    ]
    for quien, rol in ajenos:
        respuesta = await aula.pedir(metodo, ruta, cuerpo, headers_de(quien, rol))
        assert respuesta.status_code == 403, (rol, respuesta.text)
    assert (await pedir(metodo, ruta, {}, json=cuerpo)).status_code == 401
    assert (await aula.pedir("GET", aula.ruta)).json() == antes
