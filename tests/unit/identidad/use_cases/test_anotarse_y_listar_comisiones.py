"""Reglas de la inscripción por autoservicio y del listado para el estudiante (`US-13.2.2`)."""

from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import UUID, uuid4

import pytest

from src.identidad.entities.comision import Comision
from src.identidad.entities.errors import (
    ComisionCerrada,
    ComisionDeshabilitada,
    ComisionNoExiste,
    ComisionSinDocente,
    MateriaDeshabilitada,
)
from src.identidad.entities.ports.comisiones_abiertas_port import ComisionAbierta
from src.identidad.entities.ports.cursadas_anteriores_port import (
    CursadaAnterior,
    CursadasAnterioresPort,
)
from src.identidad.entities.ports.materia_port import MateriaDTO
from src.identidad.use_cases.anotarse_en_comision import AnotarseEnComisionUseCase
from src.identidad.use_cases.listar_comisiones_para_estudiante import (
    ListarComisionesParaEstudianteUseCase,
)


def _comision(**cambios: object) -> Comision:
    comision = Comision.crear(uuid4(), "lu 10-12", uuid4())
    comision.asignar_docente(uuid4())
    for campo, valor in cambios.items():
        setattr(comision, campo, valor)
    return comision


def _caso(comision: Comision | None, materia: MateriaDTO | None):
    comisiones = AsyncMock()
    comisiones.obtener_por_id.return_value = comision
    materias = AsyncMock()
    materias.obtener.return_value = materia
    inscribir = AsyncMock()
    if comision is not None:
        inscribir.execute.return_value = SimpleNamespace(comision_id=comision.id)
    return AnotarseEnComisionUseCase(comisiones, materias, inscribir), inscribir


async def test_delega_la_inscripcion_cuando_la_comision_se_ofrece() -> None:
    """Delega la inscripcion cuando la comision se ofrece."""
    comision = _comision()
    caso, inscribir = _caso(comision, MateriaDTO(comision.materia_id, "IS"))
    estudiante = uuid4()

    assert await caso.execute(estudiante, comision.id) == comision.id
    inscribir.execute.assert_awaited_once_with(estudiante, comision.id)


async def test_comision_inexistente() -> None:
    """Comision inexistente."""
    caso, inscribir = _caso(None, None)

    with pytest.raises(ComisionNoExiste):
        await caso.execute(uuid4(), uuid4())
    inscribir.execute.assert_not_awaited()


@pytest.mark.parametrize(
    ("cambios", "error"),
    [
        ({"cerrada": True}, ComisionCerrada),
        ({"activa": False}, ComisionDeshabilitada),
        ({"docentes_asignados": []}, ComisionSinDocente),
    ],
)
async def test_comision_que_no_se_ofrece(cambios, error) -> None:
    """Comision que no se ofrece."""
    comision = _comision(**cambios)
    caso, inscribir = _caso(comision, MateriaDTO(comision.materia_id, "IS"))

    with pytest.raises(error):
        await caso.execute(uuid4(), comision.id)
    inscribir.execute.assert_not_awaited()


@pytest.mark.parametrize("existe", [True, False])
async def test_materia_de_baja_o_inexistente(existe: bool) -> None:
    """Materia de baja o inexistente."""
    comision = _comision()
    materia = MateriaDTO(comision.materia_id, "IS", activa=False) if existe else None
    caso, inscribir = _caso(comision, materia)

    with pytest.raises(MateriaDeshabilitada):
        await caso.execute(uuid4(), comision.id)
    inscribir.execute.assert_not_awaited()


IS, GP, BAJA, FANTASMA = uuid4(), uuid4(), uuid4(), uuid4()
MATERIAS = {
    IS: MateriaDTO(IS, "Ingeniería de Software"),
    GP: MateriaDTO(GP, "gestión de Proyectos"),
    BAJA: MateriaDTO(BAJA, "Algoritmos", activa=False),
}


def _abierta(
    materia: UUID, horario: str, inscripto: bool = False, docentes: tuple[str, ...] = ("Ana",)
) -> ComisionAbierta:
    return ComisionAbierta(uuid4(), materia, horario, docentes, inscripto)


async def _listar(*comisiones: ComisionAbierta):
    abiertas = AsyncMock()
    abiertas.listar.return_value = list(comisiones)
    materias = AsyncMock()
    materias.obtener.side_effect = MATERIAS.get
    return await ListarComisionesParaEstudianteUseCase(
        abiertas, _SinAnteriores(), materias
    ).execute(uuid4())


async def test_separa_lo_que_cursa_de_lo_que_se_ofrece() -> None:
    """Separa lo que cursa de lo que se ofrece."""
    propia, ajena = _abierta(IS, "lu", inscripto=True), _abierta(GP, "ma")

    resultado = await _listar(propia, ajena)

    assert [c.id for c in resultado.cursando] == [propia.id]
    assert [c.id for c in resultado.abiertas] == [ajena.id]


async def test_marca_las_de_una_materia_que_ya_cursa() -> None:
    """Marca las de una materia que ya cursa."""
    resultado = await _listar(
        _abierta(IS, "lu", inscripto=True), _abierta(IS, "ma"), _abierta(GP, "mi")
    )

    marcas = {c.horario: c.ya_cursa_la_materia for c in resultado.abiertas}
    assert marcas == {"ma": True, "mi": False}


async def test_no_ofrece_sin_docente_ni_de_materia_de_baja() -> None:
    """No ofrece sin docente ni de materia de baja."""
    resultado = await _listar(_abierta(IS, "lu", docentes=()), _abierta(BAJA, "ma"))

    assert resultado.abiertas == []


async def test_lo_que_cursa_se_muestra_aunque_ya_no_se_ofrezca() -> None:
    """Lo que cursa se muestra aunque ya no se ofrezca."""
    resultado = await _listar(
        _abierta(BAJA, "lu", inscripto=True), _abierta(IS, "ma", True, docentes=())
    )

    assert len(resultado.cursando) == 2


async def test_omite_comisiones_de_una_materia_inexistente() -> None:
    """Omite comisiones de una materia inexistente."""
    resultado = await _listar(_abierta(FANTASMA, "lu"))

    assert resultado.abiertas == []


async def test_ordena_por_materia_sin_distinguir_mayusculas_y_por_horario() -> None:
    """Ordena por materia sin distinguir mayusculas y por horario."""
    resultado = await _listar(_abierta(IS, "mi"), _abierta(IS, "lu"), _abierta(GP, "vi"))

    assert [(c.materia, c.horario) for c in resultado.abiertas] == [
        ("gestión de Proyectos", "vi"),
        ("Ingeniería de Software", "lu"),
        ("Ingeniería de Software", "mi"),
    ]


class _SinAnteriores(CursadasAnterioresPort):
    """Un estudiante sin cursadas anteriores."""

    async def listar(self, estudiante_id: UUID) -> list[CursadaAnterior]:
        return []
