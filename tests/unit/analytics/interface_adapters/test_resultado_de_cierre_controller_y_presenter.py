"""Presenter y controller del resultado final de una comisión (`US-MF-04b`)."""

from __future__ import annotations

from uuid import uuid4

import pytest

from src.analytics.entities.errors import ComisionNoCerrada
from src.analytics.entities.ports.actividades_de_comision_consulta_port import ActividadDeComision
from src.analytics.entities.ports.comision_consulta_port import EstudianteResumen
from src.analytics.entities.ports.sesion_en_vivo_desempeno_consulta_port import SesionDeComision
from src.analytics.interface_adapters.controllers.analytics_resultado_cierre_controller import (
    AnalyticsResultadoCierreController,
)
from src.analytics.use_cases._acceso_a_comision import AccesoAComision
from src.analytics.use_cases._datos_de_cierre import LectorDeDatosDeCierre
from src.analytics.use_cases._foto_de_cierre import TomadorDeFoto
from src.analytics.use_cases._periodo_abierto_de_cierre import LectorDePeriodoAbierto
from src.analytics.use_cases.generar_reporte_de_cierre import GenerarReporteDeCierreUseCase
from src.analytics.use_cases.obtener_resultado_de_cierre import ObtenerResultadoDeCierreUseCase
from src.analytics.use_cases.prever_resultado_de_cierre import PreverResultadoDeCierreUseCase
from tests.unit.analytics.use_cases._fakes import (
    AHORA,
    FakeComisiones,
    FakeEvaluaciones,
    FakeFotos,
    FakeMaterias,
    FakeParametros,
    FakePdf,
    FakeSesiones,
    RelojFijo,
    finalizada,
)

pytestmark = pytest.mark.historia("US-MF-04b")


def _controller(cerrada: bool = True) -> tuple[AnalyticsResultadoCierreController, object, object]:
    docente, comision, materia = uuid4(), uuid4(), uuid4()
    ana, beto, actividad = (
        EstudianteResumen(uuid4(), "Acosta, Ana"),
        EstudianteResumen(uuid4(), "Benítez, Beto"),
        uuid4(),
    )
    comisiones = FakeComisiones(
        comision,
        materia,
        [ana, beto],
        {docente},
        **({} if cerrada else {"cerrada_en": None}),  # type: ignore[arg-type]
    )
    evaluaciones = FakeEvaluaciones(
        [ActividadDeComision(actividad, "Unidad 1")],
        [finalizada(ana.id, actividad, 3, 1, 4)],
    )
    lector = LectorDeDatosDeCierre(
        comisiones,
        LectorDePeriodoAbierto(evaluaciones, evaluaciones, RelojFijo()),
        FakeSesiones([SesionDeComision(uuid4(), AHORA, {ana.id: 10})]),
        FakeMaterias(),
    )
    obtener = ObtenerResultadoDeCierreUseCase(
        comisiones, TomadorDeFoto(lector, FakeParametros(), RelojFijo()), FakeFotos()
    )
    controller = AnalyticsResultadoCierreController(
        obtener,
        GenerarReporteDeCierreUseCase(obtener, FakePdf(), RelojFijo()),
        PreverResultadoDeCierreUseCase(AccesoAComision(comisiones), lector),
    )
    return controller, comision, docente


@pytest.mark.asyncio
async def test_el_presenter_arma_la_salida_de_la_api_con_numeros_y_sin_dato() -> None:
    controller, comision, docente = _controller()

    salida = await controller.obtener_resultado(comision, docente)  # type: ignore[arg-type]

    assert salida.comision_id == comision
    assert salida.materia_nombre == "Ingeniería de Software"
    assert salida.politica_id == "ponderada-v1"
    assert salida.peso_evaluaciones == 0.5
    assert salida.no_realizada_cuenta_cero is True
    assert [a.titulo for a in salida.actividades] == ["Unidad 1"]
    ana, beto = salida.filas
    assert (ana.evaluaciones, ana.en_vivo, ana.final) == (7.5, 10.0, 8.8)
    assert (beto.evaluaciones, beto.en_vivo) == (0.0, 0.0)


@pytest.mark.asyncio
async def test_el_controller_entrega_el_pdf_y_su_nombre() -> None:
    controller, comision, docente = _controller()

    reporte = await controller.generar_reporte(comision, docente)  # type: ignore[arg-type]

    assert reporte.contenido.startswith(b"%PDF")
    assert reporte.nombre_archivo.endswith(".pdf")


@pytest.mark.asyncio
async def test_con_la_comision_abierta_el_controller_no_traduce_el_error() -> None:
    controller, comision, docente = _controller(cerrada=False)

    with pytest.raises(ComisionNoCerrada):
        await controller.obtener_resultado(comision, docente)  # type: ignore[arg-type]
