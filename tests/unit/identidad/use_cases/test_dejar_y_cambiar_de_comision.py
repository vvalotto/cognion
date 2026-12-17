"""Reglas de dejar la materia, cambiar de comisión y cursadas anteriores (`US-13.2.3`)."""

from __future__ import annotations

from datetime import UTC, datetime
from unittest.mock import AsyncMock
from uuid import UUID, uuid4

import pytest

from src.identidad.entities.comision import Comision
from src.identidad.entities.errors import (
    ComisionCerrada,
    ComisionDeshabilitada,
    ComisionNoExiste,
    ComisionSinDocente,
    InscripcionNoActiva,
    MateriaDeshabilitada,
    NoCursaLaMateria,
    TieneEvaluacionSinTerminar,
    UsuarioNoExiste,
    YaCursaLaMateria,
)
from src.identidad.entities.inscripcion import EstadoInscripcion, Inscripcion
from src.identidad.entities.ports.cursadas_anteriores_port import (
    CursadaAnterior,
    MotivoDeCursadaAnterior,
)
from src.identidad.entities.ports.materia_port import MateriaDTO
from src.identidad.use_cases.cambiar_de_comision import CambiarDeComisionUseCase
from src.identidad.use_cases.dar_de_baja_inscripcion import DarDeBajaInscripcionUseCase
from src.identidad.use_cases.dejar_la_materia import DejarLaMateriaUseCase
from src.identidad.use_cases.listar_comisiones_para_estudiante import (
    ListarComisionesParaEstudianteUseCase,
)
from tests.unit.inc1._fakes import FakeEvaluacionConsultaPort

AHORA = datetime(2026, 12, 17, tzinfo=UTC)
ANTES = datetime(2026, 3, 1, tzinfo=UTC)
MATERIA = uuid4()


def _comision(**cambios: object) -> Comision:
    comision = Comision.crear(MATERIA, "lu 10-12", uuid4())
    comision.asignar_docente(uuid4())
    for campo, valor in cambios.items():
        setattr(comision, campo, valor)
    return comision


class _Escenario:
    """Un estudiante con inscripciones en memoria y dos comisiones de la misma materia."""

    def __init__(self) -> None:
        self.estudiante = uuid4()
        self.lunes = _comision()
        self.martes = _comision()
        self.inscripciones: dict[UUID, Inscripcion] = {}
        self.escrituras = 0
        self.materia: MateriaDTO | None = MateriaDTO(MATERIA, "IS")
        self.evaluaciones = FakeEvaluacionConsultaPort()
        self.cursa: UUID | None = None

        self.comisiones = AsyncMock()
        por_id = {self.lunes.id: self.lunes, self.martes.id: self.martes}
        self.comisiones.obtener_por_id.side_effect = por_id.get
        self.materias = AsyncMock()
        self.materias.obtener.side_effect = lambda _: self.materia
        self.repo = AsyncMock()
        self.repo.bloquear_estudiante.return_value = True
        self.repo.obtener.side_effect = lambda _, comision: self.inscripciones.get(comision)
        self.repo.comision_que_cursa.side_effect = lambda *_: self.cursa
        self.repo.guardar.side_effect = self._guardar
        self.reloj = AsyncMock()
        self.reloj.ahora = lambda: AHORA

    def _guardar(self, inscripcion: Inscripcion) -> None:
        self.escrituras += 1
        self.inscripciones[inscripcion.comision_id] = inscripcion

    def anotado_en(self, comision: Comision) -> None:
        self.inscripciones[comision.id] = Inscripcion(self.estudiante, comision.id, ANTES)
        self.cursa = comision.id

    def a_medias_en(self, comision: Comision, *titulos: str) -> None:
        self.evaluaciones.sin_terminar[(self.estudiante, comision.id)] = list(titulos)

    async def dejar(self, comision_id: UUID) -> None:
        caso = DejarLaMateriaUseCase(
            self.comisiones, self.evaluaciones, DarDeBajaInscripcionUseCase(self.repo, self.reloj)
        )
        await caso.execute(self.estudiante, comision_id)

    async def cambiar(self, comision_id: UUID) -> UUID:
        caso = CambiarDeComisionUseCase(
            self.comisiones, self.materias, self.repo, self.evaluaciones, self.reloj
        )
        return await caso.execute(self.estudiante, comision_id)


@pytest.fixture(name="e")
def _e() -> _Escenario:
    return _Escenario()


async def test_dejar_da_la_baja_con_el_estudiante_como_autor(e: _Escenario) -> None:
    """La baja queda con fecha y con el propio estudiante como autor."""
    e.anotado_en(e.lunes)

    await e.dejar(e.lunes.id)

    baja = e.inscripciones[e.lunes.id]
    assert (baja.estado, baja.baja_en, baja.baja_por) == (
        EstadoInscripcion.DE_BAJA,
        AHORA,
        e.estudiante,
    )


async def test_dejar_sin_estar_anotado(e: _Escenario) -> None:
    """Sin inscripción no hay nada que dar de baja."""
    with pytest.raises(InscripcionNoActiva):
        await e.dejar(e.lunes.id)
    assert e.escrituras == 0


async def test_dejar_una_comision_inexistente(e: _Escenario) -> None:
    """Una comisión que no existe se informa como tal."""
    with pytest.raises(ComisionNoExiste):
        await e.dejar(uuid4())


@pytest.mark.parametrize(
    ("campo", "valor", "error"),
    [("cerrada", True, ComisionCerrada), ("activa", False, ComisionDeshabilitada)],
)
async def test_dejar_una_cursada_terminada(e: _Escenario, campo, valor, error) -> None:
    """Una comisión cerrada o dada de baja no se deja."""
    e.anotado_en(e.lunes)
    setattr(e.lunes, campo, valor)

    with pytest.raises(error):
        await e.dejar(e.lunes.id)
    assert e.escrituras == 0


async def test_dejar_con_una_evaluacion_a_medias(e: _Escenario) -> None:
    """El error nombra la actividad y no se escribe nada."""
    e.anotado_en(e.lunes)
    e.a_medias_en(e.lunes, "Parcial 1")

    with pytest.raises(TieneEvaluacionSinTerminar) as error:
        await e.dejar(e.lunes.id)

    assert error.value.detalle() == {
        "codigo": "tiene_evaluacion_sin_terminar",
        "mensaje": "Tenés sin terminar Parcial 1.",
        "actividades": ["Parcial 1"],
    }
    assert e.escrituras == 0


async def test_cambiar_da_la_baja_en_origen_y_el_alta_en_destino(e: _Escenario) -> None:
    """Queda activa solo la de destino."""
    e.anotado_en(e.lunes)

    assert await e.cambiar(e.martes.id) == e.martes.id

    assert e.inscripciones[e.lunes.id].estado is EstadoInscripcion.DE_BAJA
    assert e.inscripciones[e.martes.id].esta_activa


async def test_cambiar_reactiva_la_inscripcion_anterior(e: _Escenario) -> None:
    """Si ya había estado en el destino, se reactiva esa inscripción."""
    e.anotado_en(e.lunes)
    previa = Inscripcion(e.estudiante, e.martes.id, ANTES)
    previa.dar_de_baja(e.estudiante, ANTES)
    e.inscripciones[e.martes.id] = previa

    await e.cambiar(e.martes.id)

    assert e.inscripciones[e.martes.id] is previa
    assert (previa.esta_activa, previa.inscripta_en, previa.baja_en) == (True, AHORA, None)


@pytest.mark.parametrize(
    ("campo", "valor", "error"),
    [
        ("cerrada", True, ComisionCerrada),
        ("activa", False, ComisionDeshabilitada),
        ("docentes_asignados", [], ComisionSinDocente),
    ],
)
async def test_cambiar_a_un_destino_que_no_se_ofrece_no_escribe(
    e: _Escenario, campo, valor, error
) -> None:
    """Un destino rechazado no llega a dar la baja en origen."""
    e.anotado_en(e.lunes)
    setattr(e.martes, campo, valor)

    with pytest.raises(error):
        await e.cambiar(e.martes.id)
    assert e.escrituras == 0
    assert e.inscripciones[e.lunes.id].esta_activa


async def test_cambiar_en_una_materia_de_baja(e: _Escenario) -> None:
    """Con la materia dada de baja no se cambia de comisión."""
    e.anotado_en(e.lunes)
    e.materia = MateriaDTO(MATERIA, "IS", activa=False)

    with pytest.raises(MateriaDeshabilitada):
        await e.cambiar(e.martes.id)
    assert e.escrituras == 0


async def test_cambiar_a_una_comision_inexistente(e: _Escenario) -> None:
    """Un destino que no existe se informa como tal."""
    e.anotado_en(e.lunes)

    with pytest.raises(ComisionNoExiste):
        await e.cambiar(uuid4())
    assert e.escrituras == 0


async def test_cambiar_sin_cursar_la_materia(e: _Escenario) -> None:
    """Para entrar por primera vez está anotarse."""
    with pytest.raises(NoCursaLaMateria):
        await e.cambiar(e.martes.id)
    assert e.escrituras == 0


async def test_cambiar_a_la_comision_en_la_que_esta(e: _Escenario) -> None:
    """Cambiarse a la propia comisión es un conflicto."""
    e.anotado_en(e.lunes)

    with pytest.raises(YaCursaLaMateria):
        await e.cambiar(e.lunes.id)
    assert e.escrituras == 0


async def test_cambiar_con_una_evaluacion_a_medias_en_origen(e: _Escenario) -> None:
    """Se mira lo que dejó a medias en la comisión de la que se va."""
    e.anotado_en(e.lunes)
    e.a_medias_en(e.lunes, "Parcial 1")

    with pytest.raises(TieneEvaluacionSinTerminar):
        await e.cambiar(e.martes.id)
    assert e.escrituras == 0


async def test_cambiar_bloquea_al_estudiante_antes_de_leer_que_cursa(e: _Escenario) -> None:
    """El bloqueo serializa dos cambios simultáneos."""
    e.anotado_en(e.lunes)

    await e.cambiar(e.martes.id)

    llamadas = [llamada[0] for llamada in e.repo.method_calls]
    assert llamadas.index("bloquear_estudiante") < llamadas.index("comision_que_cursa")


async def test_cambiar_de_un_estudiante_inexistente(e: _Escenario) -> None:
    """Sin fila de estudiante no hay a quién bloquear."""
    e.repo.bloquear_estudiante.return_value = False

    with pytest.raises(UsuarioNoExiste):
        await e.cambiar(e.martes.id)


async def test_cambiar_si_la_inscripcion_de_origen_desaparecio(e: _Escenario) -> None:
    """Si la comisión que cursa no tiene fila, se informa sin escribir."""
    e.cursa = e.lunes.id

    with pytest.raises(InscripcionNoActiva):
        await e.cambiar(e.martes.id)
    assert e.escrituras == 0


async def test_el_listado_resuelve_la_materia_de_cada_cursada_anterior() -> None:
    """Conserva el orden recibido y omite las de una materia inexistente."""
    otra = uuid4()
    anteriores = AsyncMock()
    anteriores.listar.return_value = [
        CursadaAnterior(
            uuid4(), MATERIA, "lu", ("Ana",), MotivoDeCursadaAnterior.LA_DEJASTE, AHORA
        ),
        CursadaAnterior(uuid4(), otra, "ma", (), MotivoDeCursadaAnterior.CERRADA, None),
        CursadaAnterior(uuid4(), MATERIA, "mi", (), MotivoDeCursadaAnterior.CERRADA, ANTES),
    ]
    abiertas = AsyncMock()
    abiertas.listar.return_value = []
    materias = AsyncMock()
    materias.obtener.side_effect = {MATERIA: MateriaDTO(MATERIA, "IS")}.get

    resultado = await ListarComisionesParaEstudianteUseCase(abiertas, anteriores, materias).execute(
        uuid4()
    )

    assert [(c.materia, c.horario, c.motivo, c.fecha) for c in resultado.anteriores] == [
        ("IS", "lu", "la_dejaste", AHORA),
        ("IS", "mi", "cerrada", ANTES),
    ]
    assert [c.materia_id for c in resultado.anteriores] == [MATERIA, MATERIA]  # `US-13.2.4`
