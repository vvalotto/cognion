"""Las cuatro altas de estudiante y las dos bajas, con lo nuevo de `US-RT-05`."""

from uuid import uuid4

import pytest

from src.identidad.entities.comision import Comision
from src.identidad.entities.errors import (
    ComisionCerrada,
    ComisionDeshabilitada,
    InvitacionYaUsada,
)
from src.identidad.entities.invitacion import Invitacion
from src.identidad.entities.ports.comision_query_port import EstudianteResumen
from src.identidad.use_cases.alta_de_estudiante import AltaDeEstudiante
from src.identidad.use_cases.autoregistrar_estudiante import AutoregistrarEstudianteUseCase
from src.identidad.use_cases.eliminar_comision import EliminarComisionUseCase
from src.identidad.use_cases.eliminar_cuenta import EliminarCuentaUseCase
from src.identidad.use_cases.generar_invitacion import GenerarInvitacionUseCase
from src.identidad.use_cases.generar_invitacion_grupal import GenerarInvitacionGrupalUseCase
from src.identidad.use_cases.registrar_estudiante import RegistrarEstudianteUseCase
from tests._estudiantes import estudiante_en, guardar_usuario
from tests.unit.inc1._fakes import (
    FakeComisionQueryRepository,
    FakeComisionRepository,
    FakeEvaluacionConsultaPort,
    FakeInscripcionRepository,
    FakeInvitacionRepository,
    FakeNotificador,
    FakePasswordHasher,
    FakeUsuarioRepository,
)

CLAVE = "Segura-Clave-2026!"


class _Aula:
    """Una comisión con su docente, en memoria."""

    def __init__(self) -> None:
        self.docente_id = uuid4()
        self.comision = Comision.crear(uuid4(), "lu 10-12", uuid4())
        self.comision.asignar_docente(self.docente_id)
        self.comisiones = FakeComisionRepository()
        self.comisiones.comisiones[self.comision.id] = self.comision
        self.invitaciones = FakeInvitacionRepository()
        self.usuarios = FakeUsuarioRepository()

    def registrar(self) -> RegistrarEstudianteUseCase:
        return RegistrarEstudianteUseCase(
            self.invitaciones,
            self.usuarios,
            FakePasswordHasher(),
            self.comisiones,
            AltaDeEstudiante(self.usuarios, FakeInscripcionRepository()),
        )

    async def invitacion(self) -> Invitacion:
        invitacion = Invitacion.crear(self.comision.id, self.docente_id)
        await self.invitaciones.guardar(invitacion)
        return invitacion


@pytest.mark.parametrize(
    ("cerrada", "activa", "error"),
    [(True, True, ComisionCerrada), (False, False, ComisionDeshabilitada)],
)
class TestLasCuatroAltasUsanLaMismaRegla:
    async def test_autoregistro(self, cerrada, activa, error):
        aula = _Aula()
        aula.comision.cerrada, aula.comision.activa = cerrada, activa
        caso = AutoregistrarEstudianteUseCase(
            aula.usuarios,
            FakePasswordHasher(),
            aula.comisiones,
            AltaDeEstudiante(aula.usuarios, FakeInscripcionRepository()),
        )

        with pytest.raises(error):
            await caso.execute("Ana", "ana@fiuner.edu.ar", CLAVE, aula.comision.id)

        assert aula.usuarios.usuarios == {}

    async def test_registro_con_una_invitacion_anterior(self, cerrada, activa, error):
        aula = _Aula()
        invitacion = await aula.invitacion()
        aula.comision.cerrada, aula.comision.activa = cerrada, activa

        with pytest.raises(error):
            await aula.registrar().execute(invitacion.token, "Ana", "ana@fiuner.edu.ar", CLAVE)

        assert aula.usuarios.usuarios == {}
        assert invitacion.usada_en is None

    async def test_invitacion_individual(self, cerrada, activa, error):
        aula = _Aula()
        aula.comision.cerrada, aula.comision.activa = cerrada, activa
        caso = GenerarInvitacionUseCase(aula.comisiones, aula.invitaciones, FakeNotificador())

        with pytest.raises(error):
            await caso.execute(aula.comision.id, aula.docente_id, None, aula.docente_id)

        assert aula.invitaciones.invitaciones == {}

    async def test_link_grupal(self, cerrada, activa, error):
        aula = _Aula()
        aula.comision.cerrada, aula.comision.activa = cerrada, activa
        caso = GenerarInvitacionGrupalUseCase(aula.comisiones, aula.invitaciones)

        with pytest.raises(error):
            await caso.execute(aula.comision.id, aula.docente_id)

        assert aula.invitaciones.invitaciones == {}


class TestInvitacionIndividualDeUnSoloUso:
    async def test_el_segundo_registro_con_el_mismo_link_se_rechaza(self):
        aula = _Aula()
        invitacion = await aula.invitacion()
        await aula.registrar().execute(invitacion.token, "Ana", "ana@fiuner.edu.ar", CLAVE)

        with pytest.raises(InvitacionYaUsada):
            await aula.registrar().execute(invitacion.token, "Bruno", "bruno@fiuner.edu.ar", CLAVE)

        assert len(aula.usuarios.usuarios) == 1

    async def test_la_individual_se_relee_bloqueada_antes_de_decidir(self):
        """El segundo registro la relee ya usada, no la lectura vieja que vio libre."""
        aula = _Aula()
        invitacion = await aula.invitacion()
        leidas: list[object] = []
        original = aula.invitaciones.obtener_individual_bloqueada

        async def _espiar(invitacion_id):
            leidas.append(invitacion_id)
            return await original(invitacion_id)

        aula.invitaciones.obtener_individual_bloqueada = _espiar  # type: ignore[method-assign]

        await aula.registrar().execute(invitacion.token, "Ana", "ana@fiuner.edu.ar", CLAVE)

        assert leidas == [invitacion.id]

    async def test_la_grupal_sigue_admitiendo_varios(self):
        aula = _Aula()
        grupal, _ = await GenerarInvitacionGrupalUseCase(
            aula.comisiones, aula.invitaciones
        ).execute(aula.comision.id, aula.docente_id)

        for nombre in ("ana", "bruno"):
            await aula.registrar().execute(grupal.token, nombre, f"{nombre}@fiuner.edu.ar", CLAVE)

        assert grupal.usos == 2


class _Baja:
    """Una comisión que se quiere eliminar, con todo lo que puede usarla."""

    def __init__(self) -> None:
        self.comision = Comision.crear(uuid4(), "lu 10-12", uuid4())
        self.comisiones = FakeComisionRepository()
        self.comisiones.comisiones[self.comision.id] = self.comision
        self.query = FakeComisionQueryRepository()
        self.invitaciones = FakeInvitacionRepository()
        self.actividad = FakeEvaluacionConsultaPort()

    async def eliminar(self) -> Comision | None:
        return await EliminarComisionUseCase(
            self.comisiones, self.query, self.invitaciones, self.actividad
        ).execute(self.comision.id)


class TestEliminarComision:
    async def test_sin_nada_que_la_use_se_borra(self):
        baja = _Baja()

        assert await baja.eliminar() is None
        assert baja.comision.id not in baja.comisiones.comisiones

    async def test_con_estudiantes_la_baja_es_logica(self):
        baja = _Baja()
        baja.query.estudiantes_por_comision[baja.comision.id] = [EstudianteResumen(uuid4(), "Ana")]

        resultado = await baja.eliminar()

        assert resultado is baja.comision and baja.comision.activa is False

    async def test_con_una_invitacion_la_baja_es_logica_y_la_invitacion_se_conserva(self):
        baja = _Baja()
        invitacion = Invitacion.crear(baja.comision.id, uuid4())
        await baja.invitaciones.guardar(invitacion)

        resultado = await baja.eliminar()

        assert resultado is baja.comision and baja.comision.activa is False
        assert invitacion.id in baja.invitaciones.invitaciones

    async def test_con_actividad_o_sesiones_la_baja_es_logica(self):
        baja = _Baja()
        baja.actividad.comisiones_con_actividad.add(baja.comision.id)

        resultado = await baja.eliminar()

        assert resultado is baja.comision and baja.comision.activa is False
        assert baja.comision.id in baja.comisiones.comisiones


class TestEliminarEstudianteConParticipacionEnVivo:
    def _caso(self, usuarios, consulta):
        from tests.unit.inc1._fakes import FakeTokenRecuperacionPasswordRepository

        return EliminarCuentaUseCase(
            usuarios,
            FakeComisionQueryRepository(),
            consulta,
            FakeTokenRecuperacionPasswordRepository(),
        )

    async def _estudiante(self, usuarios):
        estudiante = estudiante_en("Ana", "ana@fiuner.edu.ar", "h", uuid4())
        await guardar_usuario(usuarios, estudiante)
        return estudiante

    async def test_con_participacion_en_vivo_queda_deshabilitado(self):
        usuarios, consulta = FakeUsuarioRepository(), FakeEvaluacionConsultaPort()
        estudiante = await self._estudiante(usuarios)
        consulta.estudiantes_en_vivo.add(estudiante.id)

        resultado = await self._caso(usuarios, consulta).execute(estudiante.id)

        assert resultado is not None and resultado.deshabilitada is True
        assert estudiante.id in usuarios.usuarios

    async def test_sin_datos_se_borra(self):
        usuarios, consulta = FakeUsuarioRepository(), FakeEvaluacionConsultaPort()
        estudiante = await self._estudiante(usuarios)

        assert await self._caso(usuarios, consulta).execute(estudiante.id) is None
        assert estudiante.id not in usuarios.usuarios
