"""Casos de uso `Inscribir` y `DarDeBajaInscripcion` (`US-13.1.1`)."""

from datetime import UTC, datetime
from uuid import UUID, uuid4

import pytest

from src.identidad.entities.comision import Comision
from src.identidad.entities.errors import (
    ComisionCerrada,
    ComisionDeshabilitada,
    ComisionNoExiste,
    InscripcionNoActiva,
    UsuarioNoExiste,
    YaCursaLaMateria,
)
from src.identidad.use_cases.dar_de_baja_inscripcion import DarDeBajaInscripcionUseCase
from src.identidad.use_cases.inscribir import InscribirUseCase
from tests.unit.inc1._fakes import FakeComisionRepository, FakeInscripcionRepository

AHORA = datetime(2026, 12, 16, tzinfo=UTC)


class _Reloj:
    def ahora(self) -> datetime:
        return AHORA


class _Aula:
    """Comisiones e inscripciones en memoria, con los dos casos de uso armados."""

    def __init__(self) -> None:
        self.comisiones = FakeComisionRepository()
        self.inscripciones = FakeInscripcionRepository(self.comisiones)
        self.inscribir = InscribirUseCase(self.comisiones, self.inscripciones, _Reloj())
        self.dar_de_baja = DarDeBajaInscripcionUseCase(self.inscripciones, _Reloj())
        self.estudiante = uuid4()

    def comision(self, materia_id: UUID, activa: bool = True, cerrada: bool = False) -> UUID:
        comision = Comision.crear(materia_id, "Lu 10-12", uuid4())
        comision.activa = activa
        comision.cerrada = cerrada
        self.comisiones.comisiones[comision.id] = comision
        return comision.id


@pytest.fixture
def aula() -> _Aula:
    return _Aula()


async def test_se_inscribe_en_dos_materias(aula: _Aula) -> None:
    """La regla es por materia: otra materia no choca."""
    await aula.inscribir.execute(aula.estudiante, aula.comision(uuid4()))
    await aula.inscribir.execute(aula.estudiante, aula.comision(uuid4()))
    assert len(aula.inscripciones.inscripciones) == 2


async def test_no_admite_dos_comisiones_abiertas_de_la_misma_materia(aula: _Aula) -> None:
    """Con una inscripción activa en una comisión abierta, la segunda se rechaza."""
    materia = uuid4()
    await aula.inscribir.execute(aula.estudiante, aula.comision(materia))
    with pytest.raises(YaCursaLaMateria):
        await aula.inscribir.execute(aula.estudiante, aula.comision(materia))


async def test_recursa_si_la_comision_anterior_esta_cerrada(aula: _Aula) -> None:
    """Una inscripción en una comisión cerrada no cuenta para la regla."""
    materia = uuid4()
    anterior = aula.comision(materia)
    await aula.inscribir.execute(aula.estudiante, anterior)
    aula.comisiones.comisiones[anterior].cerrada = True
    nueva = await aula.inscribir.execute(aula.estudiante, aula.comision(materia))
    assert nueva.esta_activa


async def test_volver_reactiva_la_misma_inscripcion(aula: _Aula) -> None:
    """No se crea otra fila para el mismo par."""
    comision = aula.comision(uuid4())
    primera = await aula.inscribir.execute(aula.estudiante, comision)
    await aula.dar_de_baja.execute(aula.estudiante, comision, por=aula.estudiante)
    segunda = await aula.inscribir.execute(aula.estudiante, comision)
    assert segunda is primera
    assert segunda.esta_activa


@pytest.mark.parametrize(
    ("estado", "error"),
    [({"cerrada": True}, ComisionCerrada), ({"activa": False}, ComisionDeshabilitada)],
)
async def test_la_comision_tiene_que_admitir_estudiantes(
    aula: _Aula, estado: dict[str, bool], error: type[Exception]
) -> None:
    """Ni cerrada ni deshabilitada."""
    with pytest.raises(error):
        await aula.inscribir.execute(aula.estudiante, aula.comision(uuid4(), **estado))


async def test_la_comision_tiene_que_existir(aula: _Aula) -> None:
    """Un id desconocido se informa como tal."""
    with pytest.raises(ComisionNoExiste):
        await aula.inscribir.execute(aula.estudiante, uuid4())


async def test_el_estudiante_tiene_que_existir(aula: _Aula) -> None:
    """Sin fila de estudiante no se inscribe nada."""
    aula.inscripciones.estudiantes_inexistentes.add(aula.estudiante)
    with pytest.raises(UsuarioNoExiste):
        await aula.inscribir.execute(aula.estudiante, aula.comision(uuid4()))


async def test_la_baja_no_borra_la_inscripcion(aula: _Aula) -> None:
    """Queda de baja, con fecha y autor."""
    comision, admin = aula.comision(uuid4()), uuid4()
    await aula.inscribir.execute(aula.estudiante, comision)
    baja = await aula.dar_de_baja.execute(aula.estudiante, comision, por=admin)
    assert not baja.esta_activa
    assert (baja.baja_en, baja.baja_por) == (AHORA, admin)
    assert (aula.estudiante, comision) in aula.inscripciones.inscripciones


async def test_despues_de_dejar_puede_anotarse_en_otra_comision(aula: _Aula) -> None:
    """Una inscripción de baja no cuenta para la regla por materia."""
    materia = uuid4()
    comision = aula.comision(materia)
    await aula.inscribir.execute(aula.estudiante, comision)
    await aula.dar_de_baja.execute(aula.estudiante, comision, por=aula.estudiante)
    otra = await aula.inscribir.execute(aula.estudiante, aula.comision(materia))
    assert otra.esta_activa


async def test_dar_de_baja_sin_inscripcion_falla(aula: _Aula) -> None:
    """No hay nada que dar de baja."""
    with pytest.raises(InscripcionNoActiva):
        await aula.dar_de_baja.execute(aula.estudiante, uuid4(), por=aula.estudiante)
