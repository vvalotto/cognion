"""Lo que ve el estudiante: solo lo suyo y solo lo cerrado (`RF-34`, `RNF-SEG-2`)."""

from dataclasses import asdict
from decimal import Decimal
from uuid import uuid4

import pytest

from src.trabajos_practicos.entities.errors import TrabajoPracticoNoExiste
from src.trabajos_practicos.entities.ports.inscripciones_port import InscripcionesPort
from src.trabajos_practicos.interface_adapters.presenters.mis_trabajos_presenter import (
    presentar_mi_trabajo,
)
from src.trabajos_practicos.use_cases.detalle_de_trabajo import DetalleDeTrabajo
from src.trabajos_practicos.use_cases.mis_trabajos import (
    GrupoDelEstudianteService,
    ListarMisTrabajosUseCase,
    VerMiTrabajoUseCase,
)
from tests.unit.trabajos_practicos.use_cases.test_grupos import ANA, BRUNO, CARLA
from tests.unit.trabajos_practicos.use_cases.test_nota_final import ConFinales

pytestmark = pytest.mark.historia("US-14.3.3")


class FakeInscripciones(InscripcionesPort):
    """Comisiones por estudiante."""

    def __init__(self, por_estudiante):
        self.por_estudiante = por_estudiante

    async def comisiones_de(self, estudiante_id):
        return self.por_estudiante.get(estudiante_id, [])


class ConEstudiantes(ConFinales):
    """Agrega lo que consulta cada estudiante."""

    async def preparar(self):
        await super().preparar()
        self.inscripciones = FakeInscripciones({e: [self.comision] for e in (ANA, BRUNO, CARLA)})
        self.listar = ListarMisTrabajosUseCase(self.inscripciones, self.repo)
        return self

    async def mio(self, estudiante=ANA, trabajo_id=None):
        notas = await VerMiTrabajoUseCase(
            self.listar,
            self.grupos,
            self.evaluaciones,
            GrupoDelEstudianteService(self.participantes, self.finales),
        ).execute(estudiante, trabajo_id or self.trabajo.id)
        comision = await self.comisiones.obtener(self.comision)
        detalle = DetalleDeTrabajo(notas.cursado.trabajo, "Gestión", {comision.id: comision})
        return presentar_mi_trabajo(notas, detalle)


@pytest.fixture
async def e():
    return await ConEstudiantes().preparar()


async def test_sin_notas_ve_su_grupo_y_la_rubrica(e):
    mio = await e.mio()

    assert [(i.nombre, i.soy_yo) for i in mio.grupo.integrantes] == [
        ("Ana", True),
        ("Carla", False),
    ]
    (entrega,) = mio.entregas
    assert (entrega.nombre, entrega.estado, entrega.nota) == ("Propuesta", "sin_nota", None)
    assert all(criterio.texto and criterio.nota is None for criterio in entrega.criterios)
    assert (mio.promedio, mio.entregas_con_nota, mio.entregas_que_cuentan) == (None, 0, 1)
    assert (mio.final.estado, mio.final.nota) == ("sin_nota", None)


async def test_confirmada_sin_cerrar_no_muestra_nada_ni_lo_insinua(e):
    antes = await e.mio()

    await e.confirmar()

    assert await e.mio() == antes


async def test_cerrada_ve_la_nota_y_la_de_cada_criterio(e):
    await e.confirmar()
    await e.cerrar()

    mio = await e.mio()

    (entrega,) = mio.entregas
    assert (entrega.estado, entrega.nota.valor) == ("cerrada", Decimal("7.00"))
    assert {c.nota.valor for c in entrega.criterios} == {Decimal("7.00")}
    assert (mio.promedio.valor, mio.entregas_con_nota) == (Decimal("7.00"), 1)


async def test_reabierta_dice_en_revision_y_no_cuenta(e):
    await e.confirmar()
    await e.cerrar()
    await e.reabrir()

    mio = await e.mio()

    assert (mio.entregas[0].estado, mio.entregas[0].nota) == ("en_revision", None)
    assert all(criterio.nota is None for criterio in mio.entregas[0].criterios)
    assert mio.promedio is None


async def test_la_nota_de_otro_grupo_no_se_ve(e):
    await e.confirmar()
    await e.cerrar()

    assert (await e.mio(BRUNO)).entregas[0].estado == "sin_nota"


async def test_la_final_solo_cuando_se_cierra(e):
    await e.todo_cargado()
    sin_cerrar = (await e.mio()).final
    assert set(asdict(sin_cerrar).values()) == {"sin_nota", None, False}

    await e.cerrar_final({ANA: 8, CARLA: 8})
    final = (await e.mio()).final
    assert (final.estado, final.nota.valor, final.nota.nivel) == ("cerrada", 8, "alcanzado")
    assert (final.nota.calculo.total, final.oral, final.material) == (
        Decimal("7.50"),
        Decimal("8.00"),
        "superado",
    )

    await e.reabrir_final()
    assert (await e.mio()).final.estado == "en_revision"
    assert (await e.mio()).final.nota is None


async def test_ausente_al_oral(e):
    await e.todo_cargado()
    await e.ausencia()
    await e.cerrar_final({ANA: 4, CARLA: 8})

    final = (await e.mio()).final

    assert (final.nota.valor, final.nota.nivel, final.nota.calculo) == (4, "insuficiente", None)
    assert (final.ausente, final.oral, final.material) == (True, None, None)
    assert (await e.mio(CARLA)).final.ausente is False


async def test_sin_grupo(e):
    e.inscripciones.por_estudiante[nuevo := uuid4()] = [e.comision]

    mio = await e.mio(nuevo)

    assert (mio.grupo, mio.entregas[0].estado, mio.final.estado) == (None, "sin_nota", "sin_nota")


async def test_uno_que_no_cursa_y_uno_inexistente_responden_igual(e):
    for estudiante, trabajo_id in ((uuid4(), e.trabajo.id), (ANA, uuid4())):
        with pytest.raises(TrabajoPracticoNoExiste):
            await e.mio(estudiante, trabajo_id)


async def test_lista_uno_por_trabajo_y_salta_las_comisiones_sin_trabajo(e):
    e.inscripciones.por_estudiante[ANA] = [uuid4(), e.comision, e.comision]

    listados = await e.listar.execute(ANA)

    assert [(c.trabajo.id, c.comision_id) for c in listados] == [(e.trabajo.id, e.comision)]
