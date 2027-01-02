"""La API para revisar y cerrar contra la base: respuesta completa y datos inválidos."""

from __future__ import annotations

import pytest

from tests.integration.trabajos_practicos._api import Aula, ejecutar, limpiar, pedir

pytestmark = pytest.mark.historia("US-14.2.2")


@pytest.fixture
async def aula():
    await limpiar()
    yield await Aula.crear()
    await limpiar()


async def test_la_revision_completa(aula):
    cohesion, acoplamiento = aula.criterios.values()
    await aula.evaluar("PUT", "/observacion", {"texto": "Muy bien"})
    await aula.confirmar_con("alcanzado", "superado")

    visto = (await aula.revisar()).json()

    [renglon] = visto["notas"].pop("historial")
    assert renglon.pop("en")
    assert renglon == {
        "hecho": "evaluacion_confirmada",
        "docente": "docente",
        "criterio": None,
        "anterior": "",
        "nuevo": "",
        "nota": "8.50",
    }
    assert visto == {
        "grupo_id": aula.grupo,
        "grupo_nombre": "Grupo 1",
        "integrantes": [{"id": aula.ana, "nombre": "Ana"}],
        "entrega_id": aula.entrega,
        "entrega_nombre": "Diseño",
        "estado": "en_curso",
        "me_toca": True,
        "docentes": [
            {"id": aula.mi_id, "nombre": "docente", "confirmo": True},
            {"id": aula.laura_id, "nombre": "Laura", "confirmo": False},
        ],
        "cerrada_por": None,
        "notas": {
            "nota": {"valor": "8.50", "nivel": "superado"},
            "criterios": [
                {
                    "id": cohesion,
                    "texto": "Cohesión",
                    "nota": {"valor": "7.00", "nivel": "alcanzado"},
                    "valores": [{"docente_id": aula.mi_id, "valor": "alcanzado"}],
                },
                {
                    "id": acoplamiento,
                    "texto": "Acoplamiento",
                    "nota": {"valor": "10.00", "nivel": "superado"},
                    "valores": [{"docente_id": aula.mi_id, "valor": "superado"}],
                },
            ],
            "docentes": [
                {
                    "docente_id": aula.mi_id,
                    "nombre": "docente",
                    "nota": {"valor": "8.50", "nivel": "superado"},
                    "observacion": "Muy bien",
                }
            ],
        },
    }


@pytest.mark.parametrize("nota", ["7", "7,00", "siete", "-7.00", "7.001", ""])
async def test_la_nota_vista_tiene_dos_decimales(aula, nota):
    await aula.confirmar_con("alcanzado")

    assert (await aula.cerrar(nota)).status_code == 422


async def test_el_tablero_muestra_la_nota_cerrada_a_todos(aula):
    await aula.confirmar_con("superado")
    assert (await aula.cerrar("10.00")).status_code == 200

    for quien in (aula.yo, aula.laura):
        grupo = (await pedir("GET", aula.ruta_tablero, quien)).json()["grupos"][0]
        assert (grupo["estado"], grupo["nota"]) == (
            "cerrada",
            {"valor": "10.00", "nivel": "superado"},
        )


async def test_quien_dejo_la_comision_sigue_nombrado(aula):
    await aula.confirmar_con("alcanzado", quien=aula.laura)
    await aula.cerrar("7.00", quien=aula.laura)
    await ejecutar("DELETE FROM comision_docentes WHERE docente_id = :d", d=aula.laura_id)
    await ejecutar("UPDATE inscripcion SET estado = 'baja' WHERE estudiante_id = :e", e=aula.ana)

    visto = (await aula.revisar()).json()

    assert visto["cerrada_por"] == "Laura"
    assert [d["nombre"] for d in visto["notas"]["docentes"]] == ["Laura"]
    assert [p["nombre"] for p in visto["integrantes"]] == ["Ana"]
