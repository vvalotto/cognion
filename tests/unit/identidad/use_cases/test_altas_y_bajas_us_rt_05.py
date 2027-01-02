"""Las dos bajas (comisión y estudiante), con lo nuevo de `US-RT-05` (sin invitaciones desde `US-13.3.4`)."""

from uuid import uuid4

import pytest

from src.identidad.entities.comision import Comision
from src.identidad.entities.ports.comision_query_port import EstudianteResumen
from src.identidad.entities.usuario import Usuario
from src.identidad.use_cases.eliminar_comision import EliminarComisionUseCase
from src.identidad.use_cases.eliminar_cuenta import EliminarCuentaUseCase
from src.shared.entities.tipo_perfil import TipoPerfil
from tests._estudiantes import estudiante_en, guardar_usuario
from tests.unit.inc1._fakes import (
    FakeComisionQueryRepository,
    FakeComisionRepository,
    FakeEvaluacionConsultaPort,
    FakeUsoEnTrabajos,
    FakeUsuarioRepository,
)


class _Baja:
    """Una comisión que se quiere eliminar, con todo lo que puede usarla."""

    def __init__(self) -> None:
        self.comision = Comision.crear(uuid4(), "lu 10-12", uuid4())
        self.comisiones = FakeComisionRepository()
        self.comisiones.comisiones[self.comision.id] = self.comision
        self.query = FakeComisionQueryRepository()
        self.actividad = FakeEvaluacionConsultaPort()
        self.uso = FakeUsoEnTrabajos()

    async def eliminar(self) -> Comision | None:
        return await EliminarComisionUseCase(
            self.comisiones, self.query, self.actividad, self.uso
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

    async def test_con_actividad_o_sesiones_la_baja_es_logica(self):
        baja = _Baja()
        baja.actividad.comisiones_con_actividad.add(baja.comision.id)

        resultado = await baja.eliminar()

        assert resultado is baja.comision and baja.comision.activa is False
        assert baja.comision.id in baja.comisiones.comisiones

    @pytest.mark.historia("US-14.1.1")
    async def test_con_un_trabajo_practico_la_baja_es_logica(self):
        baja = _Baja()
        baja.uso.con_trabajo.add(baja.comision.id)

        resultado = await baja.eliminar()

        assert resultado is baja.comision and baja.comision.activa is False


class TestEliminarEstudianteConParticipacionEnVivo:
    def _caso(self, usuarios, consulta, uso=None):
        from tests.unit.inc1._fakes import FakeTokenRecuperacionPasswordRepository

        return EliminarCuentaUseCase(
            usuarios,
            FakeComisionQueryRepository(),
            consulta,
            FakeTokenRecuperacionPasswordRepository(),
            uso or FakeUsoEnTrabajos(),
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

    @pytest.mark.historia("US-14.1.2")
    async def test_quien_figura_en_un_trabajo_practico_queda_deshabilitado(self):
        usuarios, uso = FakeUsuarioRepository(), FakeUsoEnTrabajos()
        estudiante = await self._estudiante(usuarios)
        docente = Usuario.crear("Diego", "diego@fiuner.edu.ar", "h", TipoPerfil.DOCENTE)
        await usuarios.guardar(docente)
        uso.cuentas |= {estudiante.id, docente.id}

        for cuenta in (estudiante, docente):
            caso = self._caso(usuarios, FakeEvaluacionConsultaPort(), uso)
            resultado = await caso.execute(cuenta.id)
            assert resultado is not None and resultado.deshabilitada is True
