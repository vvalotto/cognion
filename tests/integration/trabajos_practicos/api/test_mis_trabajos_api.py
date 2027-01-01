"""Lo que recibe el estudiante por la API: se mira el cuerpo completo de cada respuesta."""

from __future__ import annotations

import uuid

import pytest

from src.shared.entities.tipo_perfil import TipoPerfil
from tests.integration.inc6._helpers import headers_de
from tests.integration.trabajos_practicos._api import Aula, ejecutar, limpiar, pedir

pytestmark = pytest.mark.historia("US-14.3.3")

RUTA = "/mis-trabajos-practicos"


@pytest.fixture
async def aula():
    await limpiar()
    yield await Aula.crear()
    await limpiar()


async def _mirar(quien, ruta=""):
    return await pedir("GET", f"{RUTA}{ruta}", headers_de(uuid.UUID(quien), TipoPerfil.ESTUDIANTE))


async def _cambiar_a_ana(aula):
    """Suma a Carla al Grupo 1, para que Ana pueda irse, y pasa a Ana al Grupo 2."""
    cuerpo = {"estudiante_id": aula.ana, "grupo_destino_id": aula.ajeno}
    return await pedir("POST", f"/grupos/{aula.grupo}/cambios-de-grupo", aula.yo, json=cuerpo)


async def test_la_respuesta_completa_con_todo_cerrado(aula):
    await aula.completar_final(oral=8)
    texto = "Observación privada"
    await ejecutar("UPDATE trabajo_practico_evaluacion_docente SET observacion = :t", t=texto)
    cierre = await aula.cerrar_final(ana=8)
    assert cierre.status_code == 200, cierre.text

    lista = await _mirar(aula.ana)
    respuesta = await _mirar(aula.ana, f"/{aula.trabajo['id']}")

    encabezado = {
        "id": aula.trabajo["id"],
        "nombre": "TP integrador",
        "materia_nombre": aula.trabajo["materia_nombre"],
        "horario": "Lunes 8 h",
    }
    assert lista.json() == [encabezado]
    siete = {"valor": "7.00", "nivel": "alcanzado"}
    assert respuesta.json() == {
        **encabezado,
        "pesos": {"entregas": 70, "oral": 20, "material": 10},
        "grupo": {"nombre": "Grupo 1", "integrantes": [{"nombre": "Ana", "soy_yo": True}]},
        "entregas": [
            {
                "id": aula.trabajo["entregas"][0]["id"],
                "nombre": "Propuesta",
                "consigna": "El problema a resolver",
                "estado": "anulada",
                "nota": None,
                "criterios": [{"texto": "Claridad", "nota": None}],
            },
            {
                "id": aula.entrega,
                "nombre": "Diseño",
                "consigna": "",
                "estado": "cerrada",
                "nota": siete,
                "criterios": [
                    {"texto": "Cohesión", "nota": siete},
                    {"texto": "Acoplamiento", "nota": siete},
                ],
            },
        ],
        "promedio": siete,
        "entregas_con_nota": 1,
        "entregas_que_cuentan": 1,
        "final": {
            "estado": "cerrada",
            "nota": {
                "valor": 8,
                "nivel": "alcanzado",
                "calculo": {
                    "entregas": "4.90",
                    "oral": "1.60",
                    "material": "1.00",
                    "total": "7.50",
                },
            },
            "ausente": False,
            "oral": "8.00",
            "material": "superado",
        },
    }
    for ajeno in (texto, "Laura", "docente", "Bruno", "Grupo 2", aula.laura_id, aula.mi_id):
        assert ajeno not in lista.text + respuesta.text


async def test_el_oral_de_un_companero_no_sale(aula):
    cuerpo = {"estudiantes_ids": [aula.carla]}
    await pedir("POST", f"/grupos/{aula.grupo}/integrantes", aula.yo, json=cuerpo)
    await aula.completar_final(oral=8)
    await aula.cargar("PUT", f"/orales/{aula.carla}", {"nota": 3})
    cierre = await aula.cerrar_final(ana=8, carla=7)
    assert cierre.status_code == 200, cierre.text

    de_ana = await _mirar(aula.ana, f"/{aula.trabajo['id']}")
    de_carla = await _mirar(aula.carla, f"/{aula.trabajo['id']}")

    assert [i["nombre"] for i in de_ana.json()["grupo"]["integrantes"]] == ["Ana", "Carla"]
    assert (de_ana.json()["final"]["oral"], de_carla.json()["final"]["oral"]) == ("8.00", "3.00")
    assert "3.00" not in de_ana.text
    assert "8.00" not in de_carla.text


async def test_conserva_la_nota_al_cambiar_de_grupo(aula):
    cuerpo = {"estudiantes_ids": [aula.carla]}
    await pedir("POST", f"/grupos/{aula.grupo}/integrantes", aula.yo, json=cuerpo)
    await aula.confirmar_con("alcanzado")
    assert (await aula.cerrar("7.00")).status_code == 200
    assert (await _cambiar_a_ana(aula)).status_code == 200

    visto = (await _mirar(aula.ana, f"/{aula.trabajo['id']}")).json()

    assert visto["grupo"]["nombre"] == "Grupo 2"
    assert visto["entregas"][1]["nota"] == {"valor": "7.00", "nivel": "alcanzado"}


async def test_ajeno_e_inexistente_responden_igual(aula):
    otra = await aula.catedra.comision("Martes 8 h")
    ajeno = await aula.catedra.trabajo(otra, entregas=1)

    respuestas = [await _mirar(aula.ana, f"/{i}") for i in (ajeno["id"], uuid.uuid4())]

    assert [r.status_code for r in respuestas] == [404, 404]
    cuerpos = [r.text.replace(r.url.path.rsplit("/", 1)[1], "ID") for r in respuestas]
    assert cuerpos[0] == cuerpos[1]


async def test_solo_las_inscripciones_activas_con_la_comision_abierta_o_cerrada(aula):
    await ejecutar("UPDATE comision SET cerrada = true WHERE id = :id", id=aula.comision)
    assert len((await _mirar(aula.ana)).json()) == 1

    await ejecutar("UPDATE inscripcion SET estado = 'baja' WHERE estudiante_id = :id", id=aula.ana)

    assert (await _mirar(aula.ana)).json() == []
    assert (await _mirar(aula.ana, f"/{aula.trabajo['id']}")).status_code == 404


async def test_docente_y_administrador_reciben_403(aula):
    administrador = headers_de(aula.catedra.admin_id, TipoPerfil.ADMINISTRADOR)
    for quien in (aula.yo, administrador):
        for ruta in (RUTA, f"{RUTA}/{aula.trabajo['id']}"):
            assert (await pedir("GET", ruta, quien)).status_code == 403
