"""Parámetros del cálculo por comisión y vista previa (`US-MF-04c`)."""

from __future__ import annotations

from decimal import Decimal
from uuid import uuid4

import pytest

from src.analytics.entities.calculo.parametros import ParametrosDeCalculo
from src.analytics.entities.errors import (
    ComisionNoAutorizada,
    ComisionNoExiste,
    ComisionSinEstudiantes,
    ComisionYaCerrada,
    ParametrosDeCalculoInvalidos,
)
from src.analytics.entities.ports.actividades_de_comision_consulta_port import ActividadDeComision
from src.analytics.entities.ports.comision_consulta_port import EstudianteResumen
from src.analytics.entities.ports.sesion_en_vivo_desempeno_consulta_port import SesionDeComision
from src.analytics.interface_adapters.controllers.analytics_parametros_de_calculo_controller import (
    AnalyticsParametrosDeCalculoController,
)
from src.analytics.interface_adapters.controllers.analytics_resultado_cierre_controller import (
    AnalyticsResultadoCierreController,
)
from src.analytics.interface_adapters.controllers.parametros_entrada import ParametrosEntrada
from src.analytics.use_cases._acceso_a_comision import AccesoAComision
from src.analytics.use_cases._datos_de_cierre import LectorDeDatosDeCierre
from src.analytics.use_cases._foto_de_cierre import TomadorDeFoto
from src.analytics.use_cases._periodo_abierto_de_cierre import LectorDePeriodoAbierto
from src.analytics.use_cases.consultar_parametros_de_calculo import (
    ConsultarParametrosDeCalculoUseCase,
)
from src.analytics.use_cases.guardar_parametros_de_calculo import GuardarParametrosDeCalculoUseCase
from src.analytics.use_cases.prever_resultado_de_cierre import PreverResultadoDeCierreUseCase
from tests.unit.analytics.use_cases._fakes import (
    AHORA,
    CERRADA_EN,
    FakeComisiones,
    FakeEvaluaciones,
    FakeMaterias,
    FakeParametros,
    FakeSesiones,
    RelojFijo,
    finalizada,
)

pytestmark = pytest.mark.historia("US-MF-04c")

D = Decimal
SIETE = ParametrosDeCalculo(D("0.7"), False)


class Escenario:
    """Comisión abierta: Ana rindió una de dos actividades; Beto, ninguna."""

    def __init__(self, cerrada: bool = False, existe: bool = True, vacia: bool = False) -> None:
        self.docente, self.comision, self.materia = uuid4(), uuid4(), uuid4()
        self.ana = EstudianteResumen(uuid4(), "Acosta, Ana")
        self.beto = EstudianteResumen(uuid4(), "Benítez, Beto")
        actividad, otra = uuid4(), uuid4()
        self.comisiones = FakeComisiones(
            self.comision,
            self.materia,
            [] if vacia else [self.ana, self.beto],
            {self.docente},
            cerrada_en=CERRADA_EN if cerrada else None,
            existe=existe,
        )
        evaluaciones = FakeEvaluaciones(
            [ActividadDeComision(actividad, "U1"), ActividadDeComision(otra, "U2")],
            [finalizada(self.ana.id, actividad, 4, 1, 5)],
        )
        self.lector = LectorDeDatosDeCierre(
            self.comisiones,
            LectorDePeriodoAbierto(evaluaciones, evaluaciones, RelojFijo()),
            FakeSesiones([SesionDeComision(uuid4(), AHORA, {self.ana.id: 100, self.beto.id: 200})]),
            FakeMaterias(),
        )
        self.parametros = FakeParametros()
        acceso = AccesoAComision(self.comisiones)
        self.consultar = ConsultarParametrosDeCalculoUseCase(acceso, self.parametros)
        self.guardar = GuardarParametrosDeCalculoUseCase(acceso, self.parametros, RelojFijo())
        self.prever = PreverResultadoDeCierreUseCase(acceso, self.lector)
        self.controller = AnalyticsParametrosDeCalculoController(self.consultar, self.guardar)
        # La vista previa no usa los otros dos casos de uso de este controller.
        self.resultados = AnalyticsResultadoCierreController(
            None,
            None,
            self.prever,  # type: ignore[arg-type]
        )


async def test_sin_guardar_rigen_los_de_la_politica() -> None:
    e = Escenario()

    assert await e.consultar.execute(e.comision, e.docente) == ParametrosDeCalculo()


async def test_guardar_deja_quien_y_cuando() -> None:
    e = Escenario()

    await e.guardar.execute(e.comision, e.docente, SIETE)

    guardado = e.parametros.guardados[e.comision]
    assert (guardado.actualizado_por, guardado.actualizado_en) == (e.docente, AHORA)
    assert await e.consultar.execute(e.comision, e.docente) == SIETE


async def test_la_foto_usa_los_parametros_de_la_comision() -> None:
    e = Escenario()
    await e.guardar.execute(e.comision, e.docente, SIETE)
    cierre = await e.comisiones.obtener_cierre(e.comision)
    assert cierre is not None

    foto = await TomadorDeFoto(e.lector, e.parametros, RelojFijo()).tomar(cierre, CERRADA_EN)

    ana, beto = foto.filas
    assert foto.parametros == SIETE
    assert (ana.evaluaciones, ana.final) == (D("8.0"), D("7.1"))
    assert (beto.evaluaciones, beto.final) == (None, D("10.0"))


async def test_la_vista_previa_no_guarda_nada() -> None:
    e = Escenario()

    ana, beto = await e.prever.execute(e.comision, e.docente, SIETE)

    assert (ana.final, beto.final) == (D("7.1"), D("10.0"))
    assert e.parametros.guardados == {}


async def test_comision_cerrada_permite_consultar_pero_no_cambiar_ni_prever() -> None:
    e = Escenario(cerrada=True)

    assert await e.consultar.execute(e.comision, e.docente) == ParametrosDeCalculo()
    with pytest.raises(ComisionYaCerrada):
        await e.guardar.execute(e.comision, e.docente, SIETE)
    with pytest.raises(ComisionYaCerrada):
        await e.prever.execute(e.comision, e.docente, SIETE)
    assert e.parametros.guardados == {}


@pytest.mark.parametrize(
    ("escenario", "ajeno", "error"),
    [({}, True, ComisionNoAutorizada), ({"existe": False}, False, ComisionNoExiste)],
)
async def test_las_tres_operaciones_verifican_el_acceso(
    escenario: dict[str, bool], ajeno: bool, error: type[Exception]
) -> None:
    e = Escenario(**escenario)
    docente = uuid4() if ajeno else e.docente

    with pytest.raises(error):
        await e.consultar.execute(e.comision, docente)
    with pytest.raises(error):
        await e.guardar.execute(e.comision, docente, SIETE)
    with pytest.raises(error):
        await e.prever.execute(e.comision, docente, SIETE)


async def test_vista_previa_sin_estudiantes() -> None:
    e = Escenario(vacia=True)

    with pytest.raises(ComisionSinEstudiantes):
        await e.prever.execute(e.comision, e.docente, SIETE)


@pytest.mark.parametrize("peso", ["1.2", "-0.1", "0.555"])
def test_peso_invalido(peso: str) -> None:
    with pytest.raises(ParametrosDeCalculoInvalidos):
        ParametrosDeCalculo(D(peso))


@pytest.mark.parametrize("peso", ["0", "1", "0.55", "0.50"])
def test_peso_valido(peso: str) -> None:
    assert ParametrosDeCalculo(D(peso)).peso_evaluaciones == D(peso)


async def test_el_controller_convierte_entrada_y_salida() -> None:
    e = Escenario()

    entrada = ParametrosEntrada(0.7, False)

    guardados = await e.controller.guardar(e.comision, e.docente, entrada)
    consultados = await e.controller.consultar(e.comision, e.docente)
    vista = await e.resultados.prever(e.comision, e.docente, entrada)

    assert guardados == consultados
    assert (consultados.peso_evaluaciones, consultados.no_realizada_cuenta_cero) == (0.7, False)
    assert [f.final for f in vista.filas] == [7.1, 10.0]
