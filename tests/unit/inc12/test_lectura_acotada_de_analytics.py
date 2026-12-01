"""Consulta de evaluaciones por varios estudiantes (`US-12.4.4`, `ADR-032`)."""

from __future__ import annotations

from datetime import UTC, datetime
from unittest.mock import AsyncMock
from uuid import UUID, uuid4

from src.analytics.entities.ports.evaluacion_desempeno_consulta_port import (
    EvaluacionDesempenoResumen,
    agrupar_por_estudiante,
)
from src.analytics.frameworks.adapters.evaluacion_desempeno_consulta_port_in_process import (
    EvaluacionDesempenoConsultaPortInProcess,
)


def _resumen(estudiante_id: UUID, correctas: int) -> EvaluacionDesempenoResumen:
    return EvaluacionDesempenoResumen(
        evaluacion_id=uuid4(),
        estudiante_id=estudiante_id,
        actividad_id=uuid4(),
        materia_id=uuid4(),
        finalizada_en=datetime(2026, 1, 1, tzinfo=UTC),
        cantidad_correctas=correctas,
        cantidad_incorrectas=0,
    )


class TestAgruparPorEstudiante:
    """El reparto de una lectura entre los estudiantes consultados."""

    def test_reparte_conservando_el_orden_de_cada_uno(self) -> None:
        """Los empates de los reportes dependen de ese orden."""
        ana, beto = uuid4(), uuid4()
        primero, segundo, tercero = _resumen(ana, 1), _resumen(beto, 2), _resumen(ana, 3)

        grupos = agrupar_por_estudiante([primero, segundo, tercero])

        assert grupos == {ana: [primero, tercero], beto: [segundo]}

    def test_sin_resumenes_no_hay_grupos(self) -> None:
        """Quien no finalizó nada no tiene entrada."""
        assert agrupar_por_estudiante([]) == {}


class TestListaVacia:
    """Una lista vacía de estudiantes no es «todos»."""

    async def test_las_evaluaciones_de_nadie_no_consultan_la_base(self) -> None:
        """Sin estudiantes no hay lectura."""
        sesion = AsyncMock()
        adaptador = EvaluacionDesempenoConsultaPortInProcess(sesion)

        assert await adaptador.listar_evaluaciones_finalizadas([], uuid4()) == []
        sesion.execute.assert_not_called()

    async def test_las_respuestas_de_una_comision_vacia_no_consultan_la_base(self) -> None:
        """Una comisión sin estudiantes no pasa a significar toda la materia."""
        sesion = AsyncMock()
        adaptador = EvaluacionDesempenoConsultaPortInProcess(sesion)

        assert await adaptador.listar_respuestas_vigentes_de_materia(uuid4(), []) == []
        sesion.execute.assert_not_called()
