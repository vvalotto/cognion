"""`ObtenerResultadoDeCierreUseCase` y `GenerarReporteDeCierreUseCase` (`US-MF-04b`)."""

from __future__ import annotations

from decimal import Decimal
from uuid import UUID, uuid4

import pytest

from src.analytics.entities.errors import (
    ComisionNoAutorizada,
    ComisionNoCerrada,
    ComisionNoExiste,
    ComisionSinEstudiantes,
)
from src.analytics.entities.ports.actividades_de_comision_consulta_port import ActividadDeComision
from src.analytics.entities.ports.comision_consulta_port import EstudianteResumen
from src.analytics.entities.ports.sesion_en_vivo_desempeno_consulta_port import SesionDeComision
from src.analytics.use_cases._datos_de_cierre import LectorDeDatosDeCierre
from src.analytics.use_cases._foto_de_cierre import TomadorDeFoto
from src.analytics.use_cases._periodo_abierto_de_cierre import LectorDePeriodoAbierto
from src.analytics.use_cases.generar_reporte_de_cierre import GenerarReporteDeCierreUseCase
from src.analytics.use_cases.obtener_resultado_de_cierre import ObtenerResultadoDeCierreUseCase
from tests.unit.analytics.use_cases._fakes import (
    AHORA,
    CERRADA_EN,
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

D = Decimal


class Escenario:
    """Una comisión con dos estudiantes, dos actividades y una sesión en vivo."""

    def __init__(self, **cambios: object) -> None:
        self.docente = uuid4()
        self.comision = uuid4()
        self.materia = uuid4()
        self.ana = EstudianteResumen(uuid4(), "Acosta, Ana")
        self.beto = EstudianteResumen(uuid4(), "Benítez, Beto")
        self.a1, self.a2 = uuid4(), uuid4()
        self.comisiones = FakeComisiones(
            self.comision,
            self.materia,
            cambios.pop("estudiantes", [self.beto, self.ana]),  # type: ignore[arg-type]
            {self.docente},
            **cambios,  # type: ignore[arg-type]
        )
        self.evaluaciones = FakeEvaluaciones(
            [ActividadDeComision(self.a1, "Unidad 1"), ActividadDeComision(self.a2, "Unidad 2")],
            [
                finalizada(self.ana.id, self.a1, 4, 0, 4),
                finalizada(self.ana.id, self.a2, 1, 1, 4),
                finalizada(self.beto.id, self.a1, 2, 2, 4),
                finalizada(self.beto.id, uuid4(), 4, 0, 4),  # de otra actividad: no cuenta
            ],
        )
        self.sesiones = FakeSesiones(
            [SesionDeComision(uuid4(), AHORA, {self.ana.id: 300, self.beto.id: 150})]
        )
        self.fotos = FakeFotos()
        lector = LectorDeDatosDeCierre(
            self.comisiones,
            LectorDePeriodoAbierto(self.evaluaciones, self.evaluaciones, RelojFijo()),
            self.sesiones,
            FakeMaterias(),
        )
        self.caso = ObtenerResultadoDeCierreUseCase(
            self.comisiones, TomadorDeFoto(lector, FakeParametros(), RelojFijo()), self.fotos
        )


@pytest.mark.asyncio
async def test_calcula_y_guarda_la_foto_la_primera_vez() -> None:
    e = Escenario()

    resultado = await e.caso.execute(e.comision, e.docente)

    ana, beto = resultado.filas
    assert (ana.nombre, ana.evaluaciones, ana.en_vivo, ana.final) == (
        "Acosta, Ana",
        D("6.3"),  # (10 + 2,5) / 2
        D("10.0"),
        D("8.1"),
    )
    assert (beto.evaluaciones, beto.en_vivo, beto.final) == (D("2.5"), D("5.0"), D("3.8"))
    assert resultado.cerrada_en == CERRADA_EN
    assert resultado.calculado_en == AHORA
    assert resultado.politica_id == "ponderada-v1"
    assert resultado.encabezado.materia_nombre == "Ingeniería de Software"
    assert resultado.encabezado.cerrada_por_nombre == "Víctor Valotto"
    assert [a.titulo for a in resultado.actividades] == ["Unidad 1", "Unidad 2"]
    assert len(resultado.sesiones) == 1
    assert e.fotos.guardadas == 1


@pytest.mark.asyncio
async def test_las_actividades_se_piden_al_instante_del_reloj() -> None:
    """`US-RT-03`: la lectura necesita `ahora` para dejar afuera las que no terminaron."""
    e = Escenario()

    await e.caso.execute(e.comision, e.docente)

    assert e.evaluaciones.ahora_pedida == AHORA


async def test_el_segundo_pedido_devuelve_la_misma_foto_sin_recalcular() -> None:
    e = Escenario()
    primera = await e.caso.execute(e.comision, e.docente)

    segunda = await e.caso.execute(e.comision, e.docente)

    assert segunda is primera
    assert e.fotos.guardadas == 1
    assert e.evaluaciones.pedidos == 1


@pytest.mark.asyncio
async def test_lee_las_evaluaciones_de_todo_el_roster_en_una_sola_consulta() -> None:
    e = Escenario()

    await e.caso.execute(e.comision, e.docente)

    assert e.evaluaciones.pedidos == 1


@pytest.mark.asyncio
async def test_docente_no_asignado_se_rechaza() -> None:
    e = Escenario()

    with pytest.raises(ComisionNoAutorizada):
        await e.caso.execute(e.comision, uuid4())


@pytest.mark.asyncio
async def test_comision_inexistente() -> None:
    e = Escenario(existe=False)

    with pytest.raises(ComisionNoExiste):
        await e.caso.execute(e.comision, e.docente)


@pytest.mark.asyncio
async def test_comision_abierta_no_tiene_resultado() -> None:
    e = Escenario(cerrada_en=None)

    with pytest.raises(ComisionNoCerrada):
        await e.caso.execute(e.comision, e.docente)
    assert e.fotos.guardadas == 0


@pytest.mark.asyncio
async def test_comision_sin_estudiantes() -> None:
    e = Escenario(estudiantes=[])

    with pytest.raises(ComisionSinEstudiantes):
        await e.caso.execute(e.comision, e.docente)
    assert e.fotos.guardadas == 0


@pytest.mark.asyncio
async def test_sin_sesiones_el_final_es_el_de_las_evaluaciones() -> None:
    e = Escenario()
    e.sesiones.sesiones = []

    resultado = await e.caso.execute(e.comision, e.docente)

    assert all(fila.en_vivo is None for fila in resultado.filas)
    assert [fila.final for fila in resultado.filas] == [
        fila.evaluaciones for fila in resultado.filas
    ]


@pytest.mark.asyncio
async def test_una_pregunta_sin_responder_cuenta_como_incorrecta() -> None:
    e = Escenario()
    e.evaluaciones.actividades = [ActividadDeComision(e.a1, "Unidad 1")]
    e.evaluaciones.finalizadas = [finalizada(e.ana.id, e.a1, 1, 1, 4)]
    e.sesiones.sesiones = []

    resultado = await e.caso.execute(e.comision, e.docente)

    assert resultado.filas[0].evaluaciones == D("2.5")


@pytest.mark.asyncio
async def test_si_el_adaptador_no_informa_las_asignadas_el_total_son_las_respondidas() -> None:
    e = Escenario()
    e.evaluaciones.actividades = [ActividadDeComision(e.a1, "Unidad 1")]
    e.evaluaciones.finalizadas = [finalizada(e.ana.id, e.a1, 1, 1, 0)]
    e.sesiones.sesiones = []

    resultado = await e.caso.execute(e.comision, e.docente)

    assert resultado.filas[0].evaluaciones == D("5.0")


@pytest.mark.asyncio
async def test_el_reporte_dibuja_la_foto_con_la_hora_de_argentina() -> None:
    e = Escenario()
    pdf = FakePdf()
    caso = GenerarReporteDeCierreUseCase(e.caso, pdf, RelojFijo())

    reporte = await caso.execute(e.comision, e.docente)

    assert reporte.contenido == b"%PDF-falso"
    assert reporte.nombre_archivo == "reporte-comision-lunes-18-00.pdf"
    assert pdf.recibido is not None
    assert pdf.recibido[1] == "07/12/2026 10:15"


@pytest.mark.asyncio
async def test_el_reporte_hereda_las_reglas_de_acceso() -> None:
    e = Escenario(cerrada_en=None)
    caso = GenerarReporteDeCierreUseCase(e.caso, FakePdf(), RelojFijo())

    with pytest.raises(ComisionNoCerrada):
        await caso.execute(e.comision, e.docente)
    assert isinstance(e.comision, UUID)
