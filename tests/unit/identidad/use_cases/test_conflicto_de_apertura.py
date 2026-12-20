"""Reabrir y reactivar no dejan a nadie en dos comisiones abiertas (`US-13.3.3`)."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest

from src.identidad.entities.comision import Comision
from src.identidad.entities.conflicto_de_apertura import EstudianteEnOtraComision
from src.identidad.entities.errors import ComisionConEstudiantesEnOtra, ComisionNoCerrada
from src.identidad.use_cases.activar_comision import ActivarComisionUseCase
from src.identidad.use_cases.reabrir_comision import ReabrirComisionUseCase
from tests._reloj import RelojDePrueba
from tests.unit.inc1._fakes import (
    FakeComisionRepository,
    FakeConflictoDeApertura,
    FakeNombreUsuarioQuery,
)

AHORA = datetime(2026, 12, 20, 10, 0, tzinfo=UTC)
CHOQUE = EstudianteEnOtraComision("Lucía Acosta", "Lunes 18:00")


class _Escenario:
    def __init__(self, *, activa: bool = True, cerrada: bool = True, choca: bool = True) -> None:
        self.docente = uuid4()
        self.comision = Comision.crear(uuid4(), "vi 9-11", uuid4())
        self.comision.asignar_docente(self.docente)
        self.comision.activa = activa
        self.comision.cerrada = cerrada
        self.repo = FakeComisionRepository()
        self.repo.comisiones[self.comision.id] = self.comision
        self.conflictos = FakeConflictoDeApertura()
        if choca:
            self.conflictos.choques[self.comision.id] = [CHOQUE]

    async def reabrir(self) -> None:
        use_case = ReabrirComisionUseCase(
            self.repo, FakeNombreUsuarioQuery({}), RelojDePrueba(AHORA), self.conflictos
        )
        await use_case.execute(self.comision.id, self.docente)

    async def activar(self) -> Comision:
        return await ActivarComisionUseCase(self.repo, self.conflictos).execute(self.comision.id)


class TestReabrir:
    """Reapertura con y sin choques."""

    async def test_con_un_choque_no_reabre_y_dice_quien(self):
        """Con un choque no reabre y dice quien."""
        e = _Escenario()

        with pytest.raises(ComisionConEstudiantesEnOtra) as error:
            await e.reabrir()

        assert error.value.detalle()["codigo"] == "comision_con_estudiantes_en_otra"
        assert error.value.detalle()["estudiantes"] == [
            {"nombre": "Lucía Acosta", "horario": "Lunes 18:00"}
        ]

    async def test_bloquea_a_los_inscriptos_antes_de_controlar(self):
        """Bloquea a los inscriptos antes de controlar."""
        e = _Escenario(choca=False)

        await e.reabrir()

        assert e.conflictos.bloqueadas == [e.comision.id]
        assert e.comision.cerrada is False

    async def test_los_otros_rechazos_van_antes(self):
        """Los otros rechazos van antes."""
        e = _Escenario(cerrada=False)

        with pytest.raises(ComisionNoCerrada):
            await e.reabrir()


class TestReactivar:
    """Reactivación: solo se controla si vuelve a quedar abierta."""

    async def test_una_deshabilitada_y_abierta_con_choque_no_se_activa(self):
        """Una deshabilitada y abierta con choque no se activa."""
        e = _Escenario(activa=False, cerrada=False)

        with pytest.raises(ComisionConEstudiantesEnOtra):
            await e.activar()

        assert e.comision.activa is False

    async def test_una_cerrada_se_activa_sin_controlar(self):
        """Una cerrada se activa sin controlar."""
        e = _Escenario(activa=False, cerrada=True)

        comision = await e.activar()

        assert comision.activa is True
        assert e.conflictos.bloqueadas == []

    async def test_activar_una_ya_activa_no_controla(self):
        """Activar una ya activa no controla."""
        e = _Escenario(cerrada=False)

        await e.activar()

        assert e.conflictos.bloqueadas == []
