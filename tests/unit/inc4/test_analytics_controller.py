"""Tests unitarios de `AnalyticsController` — desempeño individual (US-4.1.2, US-4.2.1, US-ADJ-45)."""

from datetime import UTC, datetime
from uuid import uuid4

import pytest

from src.analytics.entities.errors import EstudianteNoExiste
from src.analytics.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.analytics.entities.ports.estudiante_consulta_port import EstudianteConsultaPort
from src.analytics.entities.ports.evaluacion_desempeno_consulta_port import (
    EvaluacionDesempenoConsultaPort,
    EvaluacionDesempenoResumen,
    RespuestaVigente,
)
from src.analytics.entities.ports.sesion_en_vivo_desempeno_consulta_port import (
    SesionEnVivoDesempenoConsultaPort,
)
from src.analytics.interface_adapters.controllers.analytics_controller import (
    AnalyticsController,
)
from src.analytics.use_cases.obtener_desempeno_estudiante import (
    ObtenerDesempenoEstudianteUseCase,
)
from src.analytics.use_cases.obtener_evolucion_temporal_estudiante import (
    ObtenerEvolucionTemporalEstudianteUseCase,
)


class _EvaluacionDesempenoConsultaPortFake(EvaluacionDesempenoConsultaPort):
    def __init__(
        self,
        resumenes: list[EvaluacionDesempenoResumen] | None = None,
        titulos_actividades: dict | None = None,
    ) -> None:
        self._resumenes = resumenes or []
        self._titulos_actividades = titulos_actividades or {}

    def acotado_a(self, comisiones):
        return self

    async def listar_evaluaciones_finalizadas(
        self, estudiante_ids, materia_id, comisiones=None
    ) -> list[EvaluacionDesempenoResumen]:
        return self._resumenes

    async def listar_respuestas_vigentes_de_materia(
        self, materia_id, estudiante_ids, comisiones=None
    ) -> list[RespuestaVigente]:
        raise NotImplementedError

    async def listar_actividades_abiertas(self, materia_id, comision_id):
        raise NotImplementedError

    async def obtener_titulos_actividades(self, actividad_ids):
        return self._titulos_actividades

    async def obtener_nombres_de_actividades(self, actividad_ids):
        return {}

    async def obtener_actividad_resumen(self, actividad_id):
        raise NotImplementedError

    async def listar_estados_de_actividad(self, actividad_id, estudiante_ids):
        raise NotImplementedError


class _SesionEnVivoDesempenoConsultaPortFake(SesionEnVivoDesempenoConsultaPort):
    async def listar_puntajes_de_comision(self, comision_id):  # type: ignore[no-untyped-def]

        return []

    """Fake sin sesiones en vivo — irrelevante para lo que este archivo verifica (`US-ADJ-56`)."""

    async def listar_sesiones_finalizadas(self, estudiante_id, materia_id):
        return []


class _ComisionConsultaPortFake(ComisionConsultaPort):
    async def obtener_cierre(self, comision_id):  # type: ignore[no-untyped-def]

        return None

    """Fake sin comisiones — irrelevante para lo que este archivo verifica (`US-ADJ-56`)."""

    async def listar_comisiones_por_materia(self, materia_id):
        return []

    async def listar_estudiantes(self, comision_id):
        raise NotImplementedError

    async def comisiones_del_docente(self, docente_id, materia_id):
        if not await self.esta_asignado_a_materia(docente_id, materia_id):
            return frozenset()
        comisiones = await self.listar_comisiones_por_materia(materia_id)
        return frozenset(c.id for c in comisiones) or frozenset({materia_id})

    async def estudiante_estuvo_en(self, estudiante_id, comision_id):
        return True

    async def esta_asignado_a_materia(self, docente_id, materia_id) -> bool:
        return True

    async def esta_asignado_a_comision(self, docente_id, comision_id) -> bool:
        return True


class _EstudianteConsultaPortFake(EstudianteConsultaPort):
    """Fake de Estudiantes: `existentes=None` significa que todos existen."""

    def __init__(self, existentes: set | None = None) -> None:
        self._existentes = existentes

    async def existe(self, estudiante_id) -> bool:
        return self._existentes is None or estudiante_id in self._existentes


def _controller(
    evaluacion_desempeno_consulta: EvaluacionDesempenoConsultaPort | None = None,
    estudiante_consulta: EstudianteConsultaPort | None = None,
) -> AnalyticsController:
    evaluacion_desempeno_consulta = (
        evaluacion_desempeno_consulta or _EvaluacionDesempenoConsultaPortFake()
    )
    comision_consulta = _ComisionConsultaPortFake()
    return AnalyticsController(
        ObtenerDesempenoEstudianteUseCase(
            evaluacion_desempeno_consulta,
            _SesionEnVivoDesempenoConsultaPortFake(),
            comision_consulta,
        ),
        ObtenerEvolucionTemporalEstudianteUseCase(evaluacion_desempeno_consulta, comision_consulta),
        estudiante_consulta or _EstudianteConsultaPortFake(),
    )


class TestAnalyticsController:
    @pytest.mark.asyncio
    async def test_delega_en_el_use_case_y_devuelve_su_resultado(self):
        resumen = EvaluacionDesempenoResumen(
            evaluacion_id=uuid4(),
            estudiante_id=uuid4(),
            actividad_id=uuid4(),
            materia_id=uuid4(),
            finalizada_en=datetime(2026, 1, 1, tzinfo=UTC),
            cantidad_correctas=8,
            cantidad_incorrectas=2,
        )
        controller = _controller(_EvaluacionDesempenoConsultaPortFake(resumenes=[resumen]))

        resultado = await controller.obtener_mi_desempeno(uuid4(), uuid4())

        assert len(resultado.evaluaciones) == 1
        assert resultado.resumen.total_correctas == 8
        assert resultado.resumen.total_incorrectas == 2

    @pytest.mark.asyncio
    async def test_obtener_desempeno_de_estudiante_delega_en_el_mismo_use_case(self):
        """`obtener_desempeno_de_estudiante` (US-4.2.1) hace exactamente el mismo cálculo."""
        resumen = EvaluacionDesempenoResumen(
            evaluacion_id=uuid4(),
            estudiante_id=uuid4(),
            actividad_id=uuid4(),
            materia_id=uuid4(),
            finalizada_en=datetime(2026, 1, 1, tzinfo=UTC),
            cantidad_correctas=8,
            cantidad_incorrectas=2,
        )
        controller = _controller(_EvaluacionDesempenoConsultaPortFake(resumenes=[resumen]))

        resultado = await controller.obtener_desempeno_de_estudiante(uuid4(), uuid4(), uuid4())

        assert len(resultado.evaluaciones) == 1
        assert resultado.resumen.total_correctas == 8
        assert resultado.resumen.total_incorrectas == 2

    @pytest.mark.asyncio
    async def test_obtener_desempeno_de_estudiante_sin_evaluaciones_devuelve_resumen_en_cero(
        self,
    ):
        controller = _controller()

        resultado = await controller.obtener_desempeno_de_estudiante(uuid4(), uuid4(), uuid4())

        assert resultado.evaluaciones == []
        assert resultado.resumen.total_correctas == 0
        assert resultado.resumen.total_incorrectas == 0
        assert resultado.resumen.porcentaje_acierto == 0

    @pytest.mark.asyncio
    async def test_obtener_evolucion_temporal_estudiante_delega_en_el_use_case(self):
        resumen = EvaluacionDesempenoResumen(
            evaluacion_id=uuid4(),
            estudiante_id=uuid4(),
            actividad_id=uuid4(),
            materia_id=uuid4(),
            finalizada_en=datetime(2026, 1, 1, tzinfo=UTC),
            cantidad_correctas=1,
            cantidad_incorrectas=0,
        )
        controller = _controller(_EvaluacionDesempenoConsultaPortFake(resumenes=[resumen]))

        resultado = await controller.obtener_evolucion_temporal_estudiante(
            uuid4(), uuid4(), uuid4()
        )

        assert len(resultado) == 1
        assert resultado[0].porcentaje_acierto == 100

    @pytest.mark.asyncio
    async def test_desempeno_de_un_estudiante_inexistente_levanta_error(self):
        """El `estudiante_id` del path se valida antes de calcular (antes lo hacía el router)."""
        controller = _controller(estudiante_consulta=_EstudianteConsultaPortFake(existentes=set()))

        with pytest.raises(EstudianteNoExiste):
            await controller.obtener_desempeno_de_estudiante(uuid4(), uuid4(), uuid4())

    @pytest.mark.asyncio
    async def test_evolucion_de_un_estudiante_inexistente_levanta_error(self):
        controller = _controller(estudiante_consulta=_EstudianteConsultaPortFake(existentes=set()))

        with pytest.raises(EstudianteNoExiste):
            await controller.obtener_evolucion_temporal_estudiante(uuid4(), uuid4(), uuid4())

    @pytest.mark.asyncio
    async def test_mi_desempeno_no_consulta_la_existencia_del_estudiante(self):
        """Con `estudiante_id` del token no hay nada que validar."""
        controller = _controller(estudiante_consulta=_EstudianteConsultaPortFake(existentes=set()))

        resultado = await controller.obtener_mi_desempeno(uuid4(), uuid4())

        assert resultado.evaluaciones == []
