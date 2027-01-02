"""Una materia con trabajos prácticos se deshabilita en vez de borrarse (`US-14.1.1`, `ADR-044`)."""

import pytest

from src.banco_preguntas.entities.materia import Materia
from src.banco_preguntas.use_cases.eliminar_materia import EliminarMateriaUseCase
from tests.unit.inc2._fakes import (
    FakeBancoRepository,
    FakeComisionConsultaPort,
    FakeMateriaRepository,
    FakePreguntaRepository,
    FakeUsoDeMateria,
)

pytestmark = pytest.mark.historia("US-14.1.1")


@pytest.mark.parametrize("con_trabajo", [True, False])
async def test_solo_se_conserva_si_tiene_un_trabajo_practico(con_trabajo):
    materias, uso = FakeMateriaRepository(), FakeUsoDeMateria()
    materia = Materia.crear("Gestión de Proyectos")
    await materias.guardar(materia)
    if con_trabajo:
        uso.con_trabajos.add(materia.id)

    eliminar = EliminarMateriaUseCase(
        materias, FakeBancoRepository(), FakePreguntaRepository(), FakeComisionConsultaPort(), uso
    )
    resultado = await eliminar.execute(materia.id)

    guardada = await materias.obtener_por_id(materia.id)
    if con_trabajo:
        assert resultado is not None and not resultado.activa
        assert guardada is not None and not guardada.activa
    else:
        assert resultado is None
        assert guardada is None
