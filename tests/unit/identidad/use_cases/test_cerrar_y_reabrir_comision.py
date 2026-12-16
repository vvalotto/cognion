"""`CerrarComisionUseCase`, `ReabrirComisionUseCase` y los bloqueos de invitación (`US-MF-04a`)."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest

from src.identidad.entities.comision import Comision
from src.identidad.entities.errors import (
    ComisionCerrada,
    ComisionConTrabajoEnCurso,
    ComisionDeshabilitada,
    ComisionNoAutorizada,
    ComisionNoCerrada,
    ComisionNoExiste,
    ComisionYaCerrada,
)
from src.identidad.entities.ports.comision_query_port import EstudianteResumen
from src.identidad.entities.ports.evaluacion_consulta_port import TrabajoEnCurso
from src.identidad.use_cases.alta_de_estudiante import AltaDeEstudiante
from src.identidad.use_cases.autoregistrar_estudiante import AutoregistrarEstudianteUseCase
from src.identidad.use_cases.cerrar_comision import CerrarComisionUseCase
from src.identidad.use_cases.generar_invitacion import GenerarInvitacionUseCase
from src.identidad.use_cases.generar_invitacion_grupal import GenerarInvitacionGrupalUseCase
from src.identidad.use_cases.reabrir_comision import ReabrirComisionUseCase
from tests._reloj import RelojDePrueba
from tests.unit.inc1._fakes import (
    FakeComisionQueryRepository,
    FakeComisionRepository,
    FakeEvaluacionConsultaPort,
    FakeInscripcionRepository,
    FakeInvitacionRepository,
    FakeNombreUsuarioQuery,
    FakeNotificador,
    FakePasswordHasher,
    FakeUsuarioRepository,
)

AHORA = datetime(2026, 12, 6, 10, 0, tzinfo=UTC)


class _Escenario:
    def __init__(self) -> None:
        self.docente = uuid4()
        self.comision = Comision.crear(uuid4(), "lu 10-12", uuid4())
        self.comision.asignar_docente(self.docente)
        self.repo = FakeComisionRepository()
        self.repo.comisiones[self.comision.id] = self.comision
        self.query = FakeComisionQueryRepository()
        self.evaluaciones = FakeEvaluacionConsultaPort()
        self.nombres = FakeNombreUsuarioQuery({self.docente: "Víctor"})
        self.reloj = RelojDePrueba(AHORA)

    def cerrar(self) -> CerrarComisionUseCase:
        return CerrarComisionUseCase(
            self.repo, self.query, self.evaluaciones, self.nombres, self.reloj
        )

    def reabrir(self) -> ReabrirComisionUseCase:
        return ReabrirComisionUseCase(self.repo, self.nombres, self.reloj)


class TestCerrarComision:
    async def test_cierra_y_devuelve_quien_y_cuando(self):
        e = _Escenario()

        resultado = await e.cerrar().execute(e.comision.id, e.docente)

        assert e.repo.comisiones[e.comision.id].cerrada is True
        assert resultado.cerrada_por_nombre == "Víctor"
        assert resultado.comision.cerrada_en == AHORA

    async def test_consulta_el_trabajo_con_los_estudiantes_de_la_comision(self):
        e = _Escenario()
        estudiante = EstudianteResumen(id=uuid4(), nombre="Ana")
        e.query.estudiantes_por_comision[e.comision.id] = [estudiante]

        await e.cerrar().execute(e.comision.id, e.docente)

        assert e.evaluaciones.consultas_de_trabajo == [
            (e.comision.id, e.comision.materia_id, [estudiante.id], AHORA)
        ]

    async def test_con_trabajo_en_curso_no_cierra_e_informa_las_cantidades(self):
        e = _Escenario()
        e.evaluaciones.trabajo = TrabajoEnCurso(evaluaciones=2, sesiones=1, actividades=3)

        with pytest.raises(ComisionConTrabajoEnCurso) as error:
            await e.cerrar().execute(e.comision.id, e.docente)

        assert error.value.detalle()["evaluaciones"] == 2
        assert error.value.detalle()["sesiones"] == 1
        assert error.value.detalle()["actividades"] == 3
        assert e.repo.comisiones[e.comision.id].cerrada is False

    async def test_una_actividad_sin_terminar_alcanza_para_no_cerrar(self):
        """`US-RT-03`: sin evaluaciones ni sesiones, una actividad abierta o programada bloquea."""
        e = _Escenario()
        e.evaluaciones.trabajo = TrabajoEnCurso(evaluaciones=0, sesiones=0, actividades=1)

        with pytest.raises(ComisionConTrabajoEnCurso) as error:
            await e.cerrar().execute(e.comision.id, e.docente)

        assert "1 actividades" in str(error.value)
        assert e.repo.comisiones[e.comision.id].cerrada is False

    async def test_docente_no_asignado(self):
        e = _Escenario()

        with pytest.raises(ComisionNoAutorizada):
            await e.cerrar().execute(e.comision.id, uuid4())

    async def test_comision_inexistente(self):
        e = _Escenario()

        with pytest.raises(ComisionNoExiste):
            await e.cerrar().execute(uuid4(), e.docente)

    async def test_ya_cerrada(self):
        e = _Escenario()
        await e.cerrar().execute(e.comision.id, e.docente)

        with pytest.raises(ComisionYaCerrada):
            await e.cerrar().execute(e.comision.id, e.docente)

    async def test_deshabilitada(self):
        e = _Escenario()
        e.comision.deshabilitar()

        with pytest.raises(ComisionDeshabilitada):
            await e.cerrar().execute(e.comision.id, e.docente)


class TestReabrirComision:
    async def test_reabre_y_registra(self):
        e = _Escenario()
        await e.cerrar().execute(e.comision.id, e.docente)

        resultado = await e.reabrir().execute(e.comision.id, e.docente)

        assert e.repo.comisiones[e.comision.id].cerrada is False
        assert resultado.reabierta_por_nombre == "Víctor"
        assert resultado.cerrada_por_nombre == "Víctor"

    async def test_no_cerrada(self):
        e = _Escenario()

        with pytest.raises(ComisionNoCerrada):
            await e.reabrir().execute(e.comision.id, e.docente)

    async def test_docente_no_asignado(self):
        e = _Escenario()
        await e.cerrar().execute(e.comision.id, e.docente)

        with pytest.raises(ComisionNoAutorizada):
            await e.reabrir().execute(e.comision.id, uuid4())

    async def test_deshabilitada_no_se_reabre(self):
        e = _Escenario()
        await e.cerrar().execute(e.comision.id, e.docente)
        e.comision.deshabilitar()

        with pytest.raises(ComisionDeshabilitada):
            await e.reabrir().execute(e.comision.id, e.docente)


class TestBloqueosDeUnaComisionCerrada:
    async def _cerrada(self) -> _Escenario:
        e = _Escenario()
        await e.cerrar().execute(e.comision.id, e.docente)
        return e

    async def test_no_genera_link_grupal(self):
        e = await self._cerrada()

        with pytest.raises(ComisionCerrada):
            await GenerarInvitacionGrupalUseCase(e.repo, FakeInvitacionRepository()).execute(
                e.comision.id, e.docente
            )

    async def test_no_genera_invitacion_individual(self):
        e = await self._cerrada()
        caso = GenerarInvitacionUseCase(e.repo, FakeInvitacionRepository(), FakeNotificador())

        with pytest.raises(ComisionCerrada):
            await caso.execute(e.comision.id, e.docente, "a@b.com", e.docente)

    async def test_no_admite_autoregistro(self):
        e = await self._cerrada()
        caso = AutoregistrarEstudianteUseCase(
            FakeUsuarioRepository(),
            FakePasswordHasher(),
            e.repo,
            AltaDeEstudiante(FakeUsuarioRepository(), FakeInscripcionRepository()),
        )

        with pytest.raises(ComisionCerrada):
            await caso.execute("Ana", "ana@b.com", "Clave-segura-123", e.comision.id)
