from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from src.actividad_evaluativa.entities.evaluacion import Evaluacion
from src.actividad_evaluativa.entities.ports.actividad_query_port import (
    ActividadQueryPort,
    ActividadResumen,
)
from src.actividad_evaluativa.entities.ports.evaluacion_estudiante_query_port import (
    EvaluacionEstudianteQueryPort,
)
from src.actividad_evaluativa.use_cases.listar_actividades_visibles import (
    ListarActividadesVisiblesUseCase,
)
from tests.unit.inc3._fakes import COMISION_DE_PRUEBA, FakeEstudianteConsultaPort


class FakeActividadQueryPort(ActividadQueryPort):
    def __init__(self) -> None:
        self.resumenes: dict[UUID, list[ActividadResumen]] = {}

    async def listar_por_materia(self, materia_id: UUID) -> list[ActividadResumen]:
        return self.resumenes.get(materia_id, [])

    async def obtener(self, actividad_id: UUID) -> ActividadResumen | None:
        for resumenes in self.resumenes.values():
            for resumen in resumenes:
                if resumen.id == actividad_id:
                    return resumen
        return None


class FakeEvaluacionEstudianteQueryPort(EvaluacionEstudianteQueryPort):
    def __init__(self) -> None:
        self.finalizadas: set[UUID] = set()

    async def existentes_finalizadas(self, evaluacion_ids: list[UUID]) -> set[UUID]:
        return {eid for eid in evaluacion_ids if eid in self.finalizadas}


def _resumen(
    materia_id: UUID,
    ahora: datetime,
    *,
    fecha_apertura: datetime | None = None,
    fecha_cierre: datetime | None = None,
    cerrada_manualmente: bool = False,
    actividad_id: UUID | None = None,
    comisiones_ids: frozenset[UUID] | None = None,
) -> ActividadResumen:
    return ActividadResumen(
        id=actividad_id or uuid4(),
        materia_id=materia_id,
        titulo="Parcial 1",
        fecha_apertura=fecha_apertura or (ahora - timedelta(days=1)),
        fecha_cierre=fecha_cierre or (ahora + timedelta(days=7)),
        cantidad_preguntas=10,
        cantidad_intentos_permitidos=1,
        cerrada_manualmente=cerrada_manualmente,
        cantidad_evaluaciones_activas=1,
        cantidad_evaluaciones_finalizadas=0,
        comisiones_ids=comisiones_ids or frozenset({COMISION_DE_PRUEBA}),
    )


class TestListarActividadesVisiblesUseCase:
    async def test_pendiente_dentro_del_periodo_sin_evaluacion_finalizada(self):
        materia_id = uuid4()
        estudiante_id = uuid4()
        ahora = datetime.now(UTC)
        actividad_query = FakeActividadQueryPort()
        actividad_query.resumenes[materia_id] = [_resumen(materia_id, ahora)]
        evaluacion_query = FakeEvaluacionEstudianteQueryPort()
        estudiante_consulta = FakeEstudianteConsultaPort()
        use_case = ListarActividadesVisiblesUseCase(
            actividad_query, evaluacion_query, estudiante_consulta
        )

        resultado = await use_case.execute(materia_id, estudiante_id)

        assert len(resultado) == 1
        assert resultado[0].estado == "pendiente"
        assert resultado[0].evaluacion_id is None

    async def test_todavia_no_abrio_con_fecha_apertura_futura(self):
        materia_id = uuid4()
        estudiante_id = uuid4()
        ahora = datetime.now(UTC)
        actividad_query = FakeActividadQueryPort()
        actividad_query.resumenes[materia_id] = [
            _resumen(
                materia_id,
                ahora,
                fecha_apertura=ahora + timedelta(days=1),
                fecha_cierre=ahora + timedelta(days=8),
            )
        ]
        evaluacion_query = FakeEvaluacionEstudianteQueryPort()
        estudiante_consulta = FakeEstudianteConsultaPort()
        use_case = ListarActividadesVisiblesUseCase(
            actividad_query, evaluacion_query, estudiante_consulta
        )

        resultado = await use_case.execute(materia_id, estudiante_id)

        assert resultado[0].estado == "todavia_no_abrio"

    async def test_finalizada_cuando_el_estudiante_ya_tiene_evaluacion_finalizada(self):
        materia_id = uuid4()
        estudiante_id = uuid4()
        ahora = datetime.now(UTC)
        actividad_id = uuid4()
        actividad_query = FakeActividadQueryPort()
        actividad_query.resumenes[materia_id] = [
            _resumen(materia_id, ahora, actividad_id=actividad_id)
        ]
        evaluacion_query = FakeEvaluacionEstudianteQueryPort()
        evaluacion_id = Evaluacion.id_para(actividad_id, estudiante_id)
        evaluacion_query.finalizadas.add(evaluacion_id)
        estudiante_consulta = FakeEstudianteConsultaPort()
        use_case = ListarActividadesVisiblesUseCase(
            actividad_query, evaluacion_query, estudiante_consulta
        )

        resultado = await use_case.execute(materia_id, estudiante_id)

        assert resultado[0].estado == "finalizada"
        assert resultado[0].evaluacion_id == evaluacion_id

    async def _estado_de(self, resumen_kwargs: dict, *, finalizada: bool = False):
        """Lista una única actividad (con `resumen_kwargs`) y devuelve su `ActividadVisible`."""
        materia_id = uuid4()
        estudiante_id = uuid4()
        ahora = datetime.now(UTC)
        actividad_id = uuid4()
        actividad_query = FakeActividadQueryPort()
        actividad_query.resumenes[materia_id] = [
            _resumen(materia_id, ahora, actividad_id=actividad_id, **resumen_kwargs)
        ]
        evaluacion_query = FakeEvaluacionEstudianteQueryPort()
        if finalizada:
            evaluacion_query.finalizadas.add(Evaluacion.id_para(actividad_id, estudiante_id))
        use_case = ListarActividadesVisiblesUseCase(
            actividad_query, evaluacion_query, FakeEstudianteConsultaPort()
        )
        resultado = await use_case.execute(materia_id, estudiante_id)
        return resultado[0], Evaluacion.id_para(actividad_id, estudiante_id)

    async def test_vencida_por_fecha_sin_rendir_se_muestra_como_cerrada(self):
        ahora = datetime.now(UTC)

        visible, _ = await self._estado_de(
            {"fecha_apertura": ahora - timedelta(days=8), "fecha_cierre": ahora - timedelta(days=1)}
        )

        assert visible.estado == "cerrada"
        assert visible.evaluacion_id is None

    async def test_cerrada_manualmente_sin_rendir_se_muestra_como_cerrada(self):
        visible, _ = await self._estado_de({"cerrada_manualmente": True})

        assert visible.estado == "cerrada"

    async def test_cerrada_y_con_evaluacion_finalizada_gana_finalizada(self):
        ahora = datetime.now(UTC)

        visible, evaluacion_id = await self._estado_de(
            {
                "fecha_apertura": ahora - timedelta(days=8),
                "fecha_cierre": ahora - timedelta(days=1),
                "cerrada_manualmente": True,
            },
            finalizada=True,
        )

        assert visible.estado == "finalizada"
        assert visible.evaluacion_id == evaluacion_id

    async def test_actividad_restringida_a_otra_comision_no_es_visible(self):
        materia_id = uuid4()
        estudiante_id = uuid4()
        comision_estudiante = uuid4()
        comision_otra = uuid4()
        ahora = datetime.now(UTC)
        actividad_query = FakeActividadQueryPort()
        actividad_query.resumenes[materia_id] = [
            _resumen(materia_id, ahora, comisiones_ids=frozenset({comision_otra}))
        ]
        evaluacion_query = FakeEvaluacionEstudianteQueryPort()
        estudiante_consulta = FakeEstudianteConsultaPort()
        estudiante_consulta.comisiones_por_estudiante[estudiante_id] = comision_estudiante
        use_case = ListarActividadesVisiblesUseCase(
            actividad_query, evaluacion_query, estudiante_consulta
        )

        resultado = await use_case.execute(materia_id, estudiante_id)

        assert resultado == []

    async def test_actividad_restringida_a_la_comision_del_estudiante_es_visible(self):
        materia_id = uuid4()
        estudiante_id = uuid4()
        comision_estudiante = uuid4()
        ahora = datetime.now(UTC)
        actividad_query = FakeActividadQueryPort()
        actividad_query.resumenes[materia_id] = [
            _resumen(materia_id, ahora, comisiones_ids=frozenset({comision_estudiante}))
        ]
        evaluacion_query = FakeEvaluacionEstudianteQueryPort()
        estudiante_consulta = FakeEstudianteConsultaPort()
        estudiante_consulta.comisiones_por_estudiante[estudiante_id] = comision_estudiante
        use_case = ListarActividadesVisiblesUseCase(
            actividad_query, evaluacion_query, estudiante_consulta
        )

        resultado = await use_case.execute(materia_id, estudiante_id)

        assert len(resultado) == 1

    async def test_lista_vacia_si_la_materia_no_tiene_actividades(self):
        actividad_query = FakeActividadQueryPort()
        evaluacion_query = FakeEvaluacionEstudianteQueryPort()
        estudiante_consulta = FakeEstudianteConsultaPort()
        use_case = ListarActividadesVisiblesUseCase(
            actividad_query, evaluacion_query, estudiante_consulta
        )

        resultado = await use_case.execute(uuid4(), uuid4())

        assert resultado == []


class TestComisionCerrada:
    async def test_marca_las_actividades_si_la_comision_del_estudiante_esta_cerrada(self):
        materia_id, estudiante_id = uuid4(), uuid4()
        ahora = datetime.now(UTC)
        actividad_query = FakeActividadQueryPort()
        actividad_query.resumenes[materia_id] = [_resumen(materia_id, ahora)]
        estudiante_consulta = FakeEstudianteConsultaPort()
        estudiante_consulta.estudiantes_con_comision_cerrada.add(estudiante_id)
        caso = ListarActividadesVisiblesUseCase(
            actividad_query, FakeEvaluacionEstudianteQueryPort(), estudiante_consulta
        )

        resultado = await caso.execute(materia_id, estudiante_id)

        assert resultado[0].comision_cerrada is True

    async def test_sin_cierre_la_marca_es_falsa(self):
        materia_id = uuid4()
        actividad_query = FakeActividadQueryPort()
        actividad_query.resumenes[materia_id] = [_resumen(materia_id, datetime.now(UTC))]
        caso = ListarActividadesVisiblesUseCase(
            actividad_query, FakeEvaluacionEstudianteQueryPort(), FakeEstudianteConsultaPort()
        )

        resultado = await caso.execute(materia_id, uuid4())

        assert resultado[0].comision_cerrada is False


class TestSinComision:
    """`US-RT-02`: un estudiante sin comisión no ve ninguna actividad."""

    async def test_no_ve_ninguna(self):
        materia_id, estudiante_id = uuid4(), uuid4()
        ahora = datetime.now(UTC)
        actividad_query = FakeActividadQueryPort()
        actividad_query.resumenes[materia_id] = [_resumen(materia_id, ahora)]
        estudiante_consulta = FakeEstudianteConsultaPort()
        estudiante_consulta.estudiantes_sin_comision.add(estudiante_id)
        caso = ListarActividadesVisiblesUseCase(
            actividad_query, FakeEvaluacionEstudianteQueryPort(), estudiante_consulta
        )

        assert await caso.execute(materia_id, estudiante_id) == []
