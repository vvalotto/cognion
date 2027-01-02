"""Casos de uso de los grupos: permisos, bloqueo, autor y fecha."""

from uuid import uuid4

import pytest

from src.trabajos_practicos.entities.errors import (
    ComisionNoAdmiteCambios,
    DocenteNoEsDeLaComision,
    GrupoNoExiste,
    SinDocentes,
    TrabajoNoAplicado,
    YaTieneGrupo,
)
from src.trabajos_practicos.entities.grupo import Firma
from src.trabajos_practicos.entities.participantes import Participantes
from src.trabajos_practicos.interface_adapters.presenters.grupos_presenter import presentar_grupos
from src.trabajos_practicos.use_cases.armar_grupos import (
    ArmarGrupoUseCase,
    CambiarDeGrupoUseCase,
    ConsultarGruposUseCase,
    SumarEstudiantesUseCase,
)
from src.trabajos_practicos.use_cases.grupos_service import GruposService
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoDeArmar,
    PedidoDeCambioDeGrupo,
    PedidoDeDocentes,
    PedidoDeSumar,
    PedidoEnComision,
    PedidoSobreGrupo,
)
from src.trabajos_practicos.use_cases.repartir_grupos import (
    AsignarDocentesUseCase,
    QuitarCambioDeDocentesUseCase,
)
from tests.unit.trabajos_practicos._fakes import (
    AHORA,
    FakeEvaluaciones,
    FakeParticipantes,
    RelojFijo,
)
from tests.unit.trabajos_practicos.use_cases.test_casos_de_uso import Escenario

pytestmark = pytest.mark.historia("US-14.1.2")

ANA, BRUNO, CARLA = (uuid4() for _ in range(3))


class ConGrupos(Escenario):
    """Un trabajo con una entrega, en una comisión con tres estudiantes."""

    async def preparar(self):
        self.trabajo = await self.con_entrega()
        self.entrega_id = self.trabajo.entregas[0].id
        self.participantes = FakeParticipantes()
        self.participantes.por_comision[self.comision] = Participantes(
            {ANA: "Ana", BRUNO: "Bruno", CARLA: "Carla"}, {self.docente: "Yo"}
        )
        self.evaluaciones = FakeEvaluaciones()
        self.servicio = GruposService(self.permisos, self.grupos, self.participantes, RelojFijo())
        return self

    async def armar(self, *estudiantes, docente=None, comision=None):
        grupos = await ArmarGrupoUseCase(self.servicio).execute(
            PedidoDeArmar(
                docente or self.docente,
                self.trabajo.id,
                comision or self.comision,
                list(estudiantes),
            )
        )
        return grupos.grupos[-1]

    async def consultar(self, docente=None, comision=None):
        return await ConsultarGruposUseCase(self.servicio).execute(
            PedidoEnComision(docente or self.docente, self.trabajo.id, comision or self.comision)
        )


@pytest.fixture
async def e():
    return await ConGrupos().preparar()


async def test_armar_guarda_con_autor_y_fecha_y_bloquea_el_trabajo(e):
    e.repo.bloqueados.clear()

    grupo = await e.armar(ANA)

    assert e.repo.bloqueados == [e.trabajo.id]
    assert e.grupos.grupos[grupo.id].integrantes == {ANA}
    ((_, renglon),) = e.grupos.historial
    assert renglon.firma == Firma(e.docente, AHORA)


async def test_sumar_y_cambiar_de_grupo(e):
    uno, dos = await e.armar(ANA), await e.armar(CARLA)

    await SumarEstudiantesUseCase(e.servicio, e.guarda).execute(
        PedidoDeSumar(e.docente, uno.id, [BRUNO])
    )
    await CambiarDeGrupoUseCase(e.servicio, e.finales, e.guarda).execute(
        PedidoDeCambioDeGrupo(e.docente, uno.id, ANA, dos.id)
    )

    visto = await e.consultar()
    assert [g.integrantes for g in visto.grupos] == [{BRUNO}, {ANA, CARLA}]


async def test_asignar_docentes_y_quitar_el_cambio(e):
    grupo = await e.armar(ANA)
    asignar = AsignarDocentesUseCase(e.servicio, e.evaluaciones)

    await asignar.execute(PedidoDeDocentes(e.docente, grupo.id, [e.docente]))
    await asignar.execute(PedidoDeDocentes(e.docente, grupo.id, [e.docente], e.entrega_id))
    assert e.grupos.grupos[grupo.id].cambios_por_entrega == {e.entrega_id: {e.docente}}

    await QuitarCambioDeDocentesUseCase(e.servicio, e.evaluaciones).execute(
        PedidoSobreGrupo(e.docente, grupo.id), e.entrega_id
    )
    assert e.grupos.grupos[grupo.id].cambios_por_entrega == {}
    with pytest.raises(SinDocentes):
        await asignar.execute(PedidoDeDocentes(e.docente, grupo.id, [], e.entrega_id))


async def test_solo_los_docentes_de_esa_comision(e):
    """Un docente de otra comisión de la misma materia no ve ni toca estos grupos."""
    grupo, otro = await e.armar(ANA), uuid4()
    e.comisiones.agregar(e.materia, otro)

    with pytest.raises(DocenteNoEsDeLaComision):
        await e.consultar(docente=otro)
    with pytest.raises(DocenteNoEsDeLaComision):
        await e.armar(BRUNO, docente=otro)
    with pytest.raises(DocenteNoEsDeLaComision):
        await AsignarDocentesUseCase(e.servicio, e.evaluaciones).execute(
            PedidoDeDocentes(otro, grupo.id, [])
        )


async def test_la_comision_cerrada_se_consulta_y_no_se_cambia(e):
    await e.armar(ANA)
    e.comisiones.cerrar(e.comision)

    with pytest.raises(ComisionNoAdmiteCambios):
        await e.armar(BRUNO)
    assert len((await e.consultar()).grupos) == 1


async def test_lo_que_no_existe(e):
    with pytest.raises(TrabajoNoAplicado):
        await e.consultar(comision=e.comisiones.agregar(e.materia, e.docente))
    with pytest.raises(GrupoNoExiste):
        await SumarEstudiantesUseCase(e.servicio, e.guarda).execute(
            PedidoDeSumar(e.docente, uuid4(), [ANA])
        )


async def test_el_presenter_muestra_solo_a_quienes_estan_hoy(e):
    grupo = await e.armar(ANA, BRUNO)
    await AsignarDocentesUseCase(e.servicio, e.evaluaciones).execute(
        PedidoDeDocentes(e.docente, grupo.id, [e.docente], e.entrega_id)
    )
    e.participantes.por_comision[e.comision] = Participantes(
        {BRUNO: "Bruno", CARLA: "Carla"}, {e.docente: "Yo"}
    )

    salida = presentar_grupos(await e.consultar())

    (visto,) = salida.grupos
    assert visto.nombre == "Grupo 1"
    assert [p.nombre for p in visto.integrantes] == ["Bruno"]
    assert visto.docentes == []
    assert [(c.entrega_id, c.docentes[0].nombre) for c in visto.cambios_por_entrega] == [
        (e.entrega_id, "Yo")
    ]
    assert [p.nombre for p in salida.sin_grupo] == ["Carla"]
    assert [p.nombre for p in salida.docentes] == ["Yo"]
    assert salida.evaluacion_empezada is False


async def test_el_doble_del_repositorio_cumple_la_restriccion(e):
    grupo = await e.armar(ANA)
    intruso = (await e.armar(BRUNO)).id
    copia = e.grupos.grupos[intruso]
    copia.integrantes |= grupo.integrantes
    with pytest.raises(YaTieneGrupo):
        await e.grupos.guardar(copia)
