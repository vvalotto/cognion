"""Reglas de la baja de un inscripto por el docente o el administrador (`US-13.3.1`)."""

from __future__ import annotations

from datetime import UTC, datetime
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from src.identidad.entities.comision import Comision
from src.identidad.entities.errors import (
    ComisionCerrada,
    ComisionNoAutorizada,
    ComisionNoExiste,
    InscripcionNoActiva,
    TieneEvaluacionSinTerminar,
)
from src.identidad.entities.inscripcion import EstadoInscripcion, Inscripcion
from src.identidad.use_cases.dar_de_baja_estudiante import DarDeBajaEstudianteUseCase
from src.identidad.use_cases.dar_de_baja_inscripcion import DarDeBajaInscripcionUseCase
from tests.unit.inc1._fakes import FakeEvaluacionConsultaPort

AHORA = datetime(2026, 12, 19, tzinfo=UTC)


class _Escenario:
    """Una comisión con su docente y un inscripto, en memoria."""

    def __init__(self) -> None:
        self.docente = uuid4()
        self.estudiante = uuid4()
        self.comision = Comision.crear(uuid4(), "lu 10-12", uuid4())
        self.comision.asignar_docente(self.docente)
        self.inscripcion = Inscripcion(self.estudiante, self.comision.id, AHORA)
        self.evaluaciones = FakeEvaluacionConsultaPort()

        self.comisiones = AsyncMock()
        self.comisiones.obtener_por_id.side_effect = {self.comision.id: self.comision}.get
        self.repo = AsyncMock()
        self.repo.obtener.return_value = self.inscripcion
        reloj = AsyncMock()
        reloj.ahora = lambda: AHORA
        self.use_case = DarDeBajaEstudianteUseCase(
            self.comisiones, self.evaluaciones, DarDeBajaInscripcionUseCase(self.repo, reloj)
        )

    async def baja(self, por, docente_id, comision_id=None) -> None:
        await self.use_case.execute(
            comision_id or self.comision.id, self.estudiante, por, docente_id
        )


async def test_el_docente_asignado_queda_como_autor() -> None:
    e = _Escenario()

    await e.baja(e.docente, e.docente)

    assert e.inscripcion.estado is EstadoInscripcion.DE_BAJA
    assert e.inscripcion.baja_por == e.docente


async def test_el_administrador_no_necesita_estar_asignado() -> None:
    e = _Escenario()
    admin = uuid4()

    await e.baja(admin, None)

    assert e.inscripcion.baja_por == admin


@pytest.mark.parametrize(
    ("preparar", "error"),
    [
        (lambda e: setattr(e.comision, "cerrada", True), ComisionCerrada),
        (lambda e: e.inscripcion.dar_de_baja(e.estudiante, AHORA), InscripcionNoActiva),
    ],
)
async def test_rechaza_sin_escribir(preparar, error) -> None:
    e = _Escenario()
    preparar(e)

    with pytest.raises(error):
        await e.baja(e.docente, e.docente)

    e.repo.guardar.assert_not_awaited()


async def test_con_una_evaluacion_a_medias_el_mensaje_habla_del_otro() -> None:
    e = _Escenario()
    e.evaluaciones.titulos_sin_terminar = AsyncMock(return_value=["Parcial 1"])

    with pytest.raises(TieneEvaluacionSinTerminar, match="^Tiene sin terminar Parcial 1"):
        await e.baja(e.docente, e.docente)

    e.repo.guardar.assert_not_awaited()


async def test_un_docente_no_asignado_no_puede() -> None:
    e = _Escenario()
    otro = uuid4()

    with pytest.raises(ComisionNoAutorizada):
        await e.baja(otro, otro)


async def test_comision_inexistente() -> None:
    e = _Escenario()

    with pytest.raises(ComisionNoExiste):
        await e.baja(e.docente, e.docente, comision_id=uuid4())
