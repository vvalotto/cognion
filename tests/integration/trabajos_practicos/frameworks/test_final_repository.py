"""El repositorio de la evaluación final: ida y vuelta, toques simultáneos y cuentas que figuran."""

from __future__ import annotations

import asyncio
import uuid

import pytest

from src.shared.frameworks.db import unidad_de_trabajo
from src.trabajos_practicos.entities.evaluacion_de_entrega import Valor
from src.trabajos_practicos.entities.evaluacion_final import EvaluacionFinal, HechoFinal
from src.trabajos_practicos.entities.grupo import Firma
from src.trabajos_practicos.entities.ports.final_repository_port import GrupoConFinalCerrada
from src.trabajos_practicos.frameworks.repositories.final_repository import (
    SQLAlchemyFinalRepository,
)
from src.trabajos_practicos.publico import UsoDeTrabajosPracticos
from tests.integration.trabajos_practicos._api import Aula, limpiar
from tests.unit.trabajos_practicos._fakes import AHORA

pytestmark = pytest.mark.historia("US-14.3.1")


@pytest.fixture
async def aula():
    await limpiar()
    yield await Aula.crear()
    await limpiar()


async def _cambiar(aula, cambio):
    """Aplica un cambio en su propia transacción."""
    async with unidad_de_trabajo() as session:
        repositorio = SQLAlchemyFinalRepository(session)
        final = await repositorio.obtener_para_modificar(uuid.UUID(aula.grupo))
        cambio(final)
        await repositorio.guardar(final)
    return final


async def _leer(aula):
    grupo = uuid.UUID(aula.grupo)
    async with unidad_de_trabajo() as session:
        return (await SQLAlchemyFinalRepository(session).listar([grupo]))[grupo]


async def test_ida_y_vuelta_con_historial(aula):
    grupo, ana, docente = uuid.UUID(aula.grupo), uuid.UUID(aula.ana), uuid.uuid4()
    firma = Firma(docente, AHORA)
    assert await _leer(aula) == EvaluacionFinal(grupo)

    def cargar(final):
        final.evaluar_material(Valor.SUPERADO, firma)
        final.poner_oral(ana, 8, firma)
        final.marcar_ausencia(ana, True, firma)
        final.cerrar({ana: 4}, firma)

    guardada = await _cambiar(aula, cargar)

    assert await _leer(aula) == guardada
    async with unidad_de_trabajo() as session:
        repositorio = SQLAlchemyFinalRepository(session)
        historial = await repositorio.historial(grupo)
        assert [r.hecho for r in historial] == [
            HechoFinal.MATERIAL_EVALUADO,
            HechoFinal.ORAL_PUESTO,
            HechoFinal.AUSENCIA_MARCADA,
            HechoFinal.NOTA_GUARDADA,
            HechoFinal.FINAL_CERRADA,
        ]
        assert historial[1].firma == firma and historial[1].estudiante_id == ana
        trabajo, comision = uuid.UUID(aula.trabajo["id"]), uuid.UUID(aula.comision)
        assert await repositorio.cerradas(trabajo) == [GrupoConFinalCerrada(grupo, 1, comision)]
        assert await repositorio.cerradas(uuid.uuid4()) == []
        uso = UsoDeTrabajosPracticos(session)
        assert await uso.cuenta_figura(docente) and not await uso.cuenta_figura(uuid.uuid4())


async def test_varios_docentes_cargan_a_la_vez_y_no_se_pierde_nada(aula):
    ana, docentes = uuid.UUID(aula.ana), [uuid.uuid4() for _ in range(6)]

    await asyncio.gather(
        *(
            _cambiar(aula, lambda f, d=docente, n=n: f.poner_oral(ana, n, Firma(d, AHORA)))
            for n, docente in enumerate(docentes, start=1)
        )
    )

    assert (await _leer(aula)).de(ana).orales == {d: n for n, d in enumerate(docentes, start=1)}
