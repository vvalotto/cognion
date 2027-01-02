"""El resumen de la comisión y lo que falta cerrar (`RF-33`)."""

from decimal import Decimal
from uuid import uuid4

import pytest

from src.trabajos_practicos.entities.errors import DocenteNoEsDeLaComision
from src.trabajos_practicos.interface_adapters.presenters.resumen_presenter import (
    presentar_pendientes,
    presentar_resumen,
)
from src.trabajos_practicos.use_cases.consultar_resumen import (
    ConsultarPendientesUseCase,
    ConsultarResumenUseCase,
)
from src.trabajos_practicos.use_cases.detalle_de_trabajo import DetalleDeTrabajo
from src.trabajos_practicos.use_cases.pedidos import PedidoEnComision
from src.trabajos_practicos.use_cases.permisos import PermisosDeComision
from tests.unit.trabajos_practicos.use_cases.test_grupos import ANA, CARLA
from tests.unit.trabajos_practicos.use_cases.test_nota_final import ConFinales

pytestmark = pytest.mark.historia("US-14.3.2")


class ConResumen(ConFinales):
    """Agrega el resumen y los pendientes."""

    async def resumen(self, docente=None):
        pedido = PedidoEnComision(docente or self.docente, self.trabajo.id, self.comision)
        resumen = await ConsultarResumenUseCase(self.abrir_final).execute(pedido)
        comision = await self.comisiones.obtener(pedido.comision_id)
        detalle = DetalleDeTrabajo(resumen.grupos.trabajo, "Gestión", {comision.id: comision})
        return presentar_resumen(resumen, detalle)

    async def pendientes(self, docente=None, comision_id=None):
        pedido = PedidoEnComision(docente or self.docente, self.trabajo.id, self.comision)
        faltan = await ConsultarPendientesUseCase(
            PermisosDeComision(self.comisiones), self.repo, self.abrir_final
        ).execute(pedido.docente_id, comision_id or pedido.comision_id)
        return [(p.nombre, p.grupos) for p in presentar_pendientes(faltan)]

    async def estudiante(self, quien, docente=None):
        return next(e for e in (await self.resumen(docente)).estudiantes if e.id == quien)


@pytest.fixture
async def e():
    return await ConResumen().preparar()


async def test_sin_nada_cerrado_no_hay_notas(e):
    resumen = await e.resumen()

    assert (resumen.totales.entregas_cerradas, resumen.totales.entregas) == (0, 2)
    assert (resumen.totales.promedio, resumen.totales.finales_cerradas) == (None, 0)
    assert [(g.nombre, g.promedio) for g in resumen.grupos] == [
        ("Grupo 1", None),
        ("Grupo 2", None),
    ]
    assert {c.estado for g in resumen.grupos for c in g.casilleros} == {"sin_cerrar"}


async def test_una_confirmada_sin_cerrar_no_muestra_la_nota(e):
    await e.confirmar()

    casillero = (await e.resumen()).grupos[0].casilleros[0]

    assert (casillero.estado, casillero.nota) == ("sin_cerrar", None)


async def test_una_cerrada_muestra_nota_y_nivel_y_entra_en_los_promedios(e):
    await e.confirmar()
    await e.cerrar()

    resumen = await e.resumen()

    casillero = resumen.grupos[0].casilleros[0]
    assert (casillero.estado, casillero.nota.valor, casillero.nota.nivel) == (
        "cerrada",
        Decimal("7.00"),
        "alcanzado",
    )
    assert resumen.grupos[0].promedio == resumen.totales.promedio == Decimal("7.00")
    assert (resumen.totales.entregas_cerradas, resumen.totales.entregas) == (1, 2)


async def test_una_reabierta_queda_en_revision_y_sin_nota(e):
    await e.confirmar()
    await e.cerrar()
    await e.reabrir()

    resumen = await e.resumen()

    casillero = resumen.grupos[0].casilleros[0]
    assert (casillero.estado, casillero.nota) == ("en_revision", None)
    assert resumen.totales.promedio is None


async def test_de_donde_sale_la_nota_de_cada_estudiante(e):
    await e.todo_cargado()

    ana = await e.estudiante(ANA)

    assert (ana.grupo_nombre, ana.entregas, ana.oral, ana.material) == (
        "Grupo 1",
        Decimal("7.00"),
        Decimal("8.00"),
        "superado",
    )
    assert (ana.nota, ana.nivel, ana.cerrada) == (8, "alcanzado", False)


async def test_al_cerrar_la_final_deja_de_ser_provisoria(e):
    await e.con_final_cerrada()

    assert (await e.estudiante(ANA)).cerrada is True
    assert (await e.resumen()).totales.finales_cerradas == 1


async def test_quien_no_puso_su_oral_ve_que_hay_uno_pero_no_la_nota(e):
    await e.todo_cargado()

    ana = await e.estudiante(ANA, e.otra)

    assert (ana.oral, ana.oral_oculto, ana.nota, ana.nivel) == (None, True, None, None)
    assert ana.entregas == Decimal("7.00")


async def test_un_ausente_no_muestra_oral_y_tiene_4(e):
    await e.todo_cargado()
    await e.ausencia(CARLA)

    carla = await e.estudiante(CARLA)

    assert (carla.ausente, carla.oral, carla.oral_oculto) == (True, None, False)
    assert (carla.nota, carla.nivel) == (4, "insuficiente")


async def test_pendientes_cuenta_grupos_por_entrega_y_en_la_final(e):
    assert await e.pendientes() == [("Propuesta", 2), ("Nota final", 2)]

    await e.con_final_cerrada()

    assert await e.pendientes() == [("Propuesta", 1), ("Nota final", 1)]


async def test_una_comision_sin_trabajo_no_tiene_pendientes(e):
    sin_trabajo = e.comisiones.agregar(e.trabajo.materia_id, e.docente)

    assert await e.pendientes(comision_id=sin_trabajo) == []


async def test_un_docente_de_otra_comision_no_ve_nada(e):
    ajeno = uuid4()

    with pytest.raises(DocenteNoEsDeLaComision):
        await e.pendientes(ajeno)
