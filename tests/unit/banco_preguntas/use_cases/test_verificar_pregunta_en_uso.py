"""`US-RT-01`: una pregunta que una actividad o una sesión necesita no sale de su conjunto."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

import pytest

from src.banco_preguntas.entities.banco import Banco
from src.banco_preguntas.entities.dificultad import Dificultad
from src.banco_preguntas.entities.errors import BancoNoExiste, PreguntaEnUso
from src.banco_preguntas.entities.importancia import Importancia
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.banco_preguntas.entities.ports.uso_de_preguntas_port import (
    ActividadQueSortea,
    SesionEnVivoSinTerminar,
)
from src.banco_preguntas.entities.pregunta_plantilla import PreguntaPlantillaVerdaderoFalso
from src.banco_preguntas.use_cases.verificar_pregunta_en_uso import VerificarPreguntaEnUsoService
from tests.unit.inc2._fakes import (
    DOCENTE_DE_PRUEBA,
    FakeBancoRepository,
    FakeMateriaRepository,
    FakePreguntaRepository,
    FakeUsoDePreguntasPort,
    crear_verificador,
)

pytestmark = pytest.mark.historia("US-RT-01")


async def _escenario(activas: int, tema: str = "Cohesión"):
    """Un banco con `activas` preguntas del tema; devuelve (servicio, uso, preguntas)."""
    banco_repo, pregunta_repo, uso = (
        FakeBancoRepository(),
        FakePreguntaRepository(),
        FakeUsoDePreguntasPort(),
    )
    banco = Banco.crear(uuid.uuid4())
    await banco_repo.guardar(banco)
    preguntas = []
    for i in range(activas):
        p = PreguntaPlantillaVerdaderoFalso.crear(
            banco_id=banco.id,
            metadatos=MetadatosPregunta(
                texto=f"Pregunta {i}",
                unidad_tematica="Unidad 1",
                tema=tema,
                dificultad=Dificultad.MEDIO,
                importancia=Importancia.MEDIO,
            ),
            respuesta_correcta=True,
        )
        await pregunta_repo.guardar(p)
        preguntas.append(p)
    return VerificarPreguntaEnUsoService(uso, pregunta_repo, banco_repo), uso, preguntas


def _actividad(cantidad: int, tema: str | None = "Cohesión", unidad: str | None = None):
    return ActividadQueSortea(
        titulo="Parcial 1", cantidad_preguntas=cantidad, unidad_tematica=unidad, tema=tema
    )


class TestBaja:
    async def test_rechaza_si_la_actividad_quedaria_sin_preguntas_suficientes(self):
        servicio, uso, preguntas = await _escenario(5)
        uso.actividades = [_actividad(5)]

        with pytest.raises(PreguntaEnUso) as error:
            await servicio.verificar_baja(preguntas[0])

        assert error.value.codigo == "pregunta_en_uso"
        assert "Parcial 1" in str(error.value)
        assert "quedarían 4" in str(error.value)

    async def test_con_margen_se_permite(self):
        servicio, uso, preguntas = await _escenario(6)
        uso.actividades = [_actividad(5)]

        await servicio.verificar_baja(preguntas[0])

    async def test_actividad_de_otro_tema_no_cuenta(self):
        servicio, uso, preguntas = await _escenario(5)
        uso.actividades = [_actividad(5, tema="Acoplamiento")]

        await servicio.verificar_baja(preguntas[0])

    async def test_actividad_sin_tema_sortea_de_toda_la_materia(self):
        servicio, uso, preguntas = await _escenario(5)
        uso.actividades = [_actividad(5, tema=None)]

        with pytest.raises(PreguntaEnUso):
            await servicio.verificar_baja(preguntas[0])

    async def test_sesion_en_vivo_sin_terminar_la_bloquea_aunque_sobren(self):
        servicio, uso, preguntas = await _escenario(20)
        uso.sesiones = [SesionEnVivoSinTerminar(creada_en=datetime(2026, 12, 1, tzinfo=UTC))]

        with pytest.raises(PreguntaEnUso) as error:
            await servicio.verificar_baja(preguntas[0])

        assert "01/12/2026" in str(error.value)

    async def test_junta_todos_los_motivos(self):
        servicio, uso, preguntas = await _escenario(5)
        uso.actividades = [_actividad(5), _actividad(5, tema=None)]

        with pytest.raises(PreguntaEnUso) as error:
            await servicio.verificar_baja(preguntas[0])

        assert len(error.value.motivos) == 2

    async def test_banco_inexistente(self):
        servicio, _, preguntas = await _escenario(1)
        preguntas[0].banco_id = uuid.uuid4()

        with pytest.raises(BancoNoExiste):
            await servicio.verificar_baja(preguntas[0])


class TestCambioDeConjunto:
    async def test_sin_cambio_de_unidad_ni_tema_no_consulta_nada(self):
        servicio, uso, preguntas = await _escenario(5)
        uso.actividades = [_actividad(5)]

        await servicio.verificar_cambio_de_conjunto(preguntas[0], "Unidad 1", "Cohesión")

        assert uso.materias_consultadas == []

    async def test_cambiar_de_tema_rechaza_si_la_actividad_se_queda_corta(self):
        servicio, uso, preguntas = await _escenario(5)
        uso.actividades = [_actividad(5)]

        with pytest.raises(PreguntaEnUso):
            await servicio.verificar_cambio_de_conjunto(preguntas[0], "Unidad 1", "Acoplamiento")

    async def test_si_el_conjunto_de_la_actividad_incluye_el_valor_nuevo_se_permite(self):
        servicio, uso, preguntas = await _escenario(5)
        uso.actividades = [_actividad(5, tema=None, unidad="Unidad 1")]

        await servicio.verificar_cambio_de_conjunto(preguntas[0], "Unidad 1", "Acoplamiento")

    async def test_las_sesiones_no_bloquean_un_cambio_de_tema(self):
        servicio, uso, preguntas = await _escenario(1)
        uso.sesiones = [SesionEnVivoSinTerminar(creada_en=datetime(2026, 12, 1, tzinfo=UTC))]

        await servicio.verificar_cambio_de_conjunto(preguntas[0], "Unidad 1", "Acoplamiento")


class TestCasosDeUso:
    async def test_eliminar_en_uso_no_da_de_baja(self):
        from src.banco_preguntas.use_cases.eliminar_pregunta import EliminarPreguntaUseCase
        from tests.unit.inc2._fakes import FakeComisionConsultaPort

        servicio, uso, preguntas = await _escenario(5)
        uso.actividades = [_actividad(5)]
        repo = servicio._pregunta_repositorio
        caso = EliminarPreguntaUseCase(
            repo,
            crear_verificador(servicio._banco_repositorio, FakeComisionConsultaPort()),
            servicio,
        )

        with pytest.raises(PreguntaEnUso):
            await caso.execute(pregunta_id=preguntas[0].id, docente_id=DOCENTE_DE_PRUEBA)

        assert repo.preguntas[preguntas[0].id].activa is True

    async def test_editar_cambiando_el_tema_en_uso_no_crea_version(self):
        from src.banco_preguntas.use_cases.editar_pregunta import EditarPreguntaUseCase
        from src.banco_preguntas.use_cases.verificar_autorizacion_materia import (
            VerificarAutorizacionMateriaService,
        )
        from tests.unit.inc2._fakes import FakeComisionConsultaPort

        servicio, uso, preguntas = await _escenario(5)
        uso.actividades = [_actividad(5)]
        repo = servicio._pregunta_repositorio
        autorizacion = VerificarAutorizacionMateriaService(
            servicio._banco_repositorio, FakeComisionConsultaPort(), FakeMateriaRepository()
        )
        caso = EditarPreguntaUseCase(repo, autorizacion, servicio)
        p = preguntas[0]

        with pytest.raises(PreguntaEnUso):
            await caso.execute(
                pregunta_id=p.id,
                metadatos=MetadatosPregunta(
                    texto=p.texto,
                    unidad_tematica=p.unidad_tematica,
                    tema="Otro",
                    dificultad=p.dificultad,
                    importancia=p.importancia,
                ),
                respuesta_correcta=p.respuesta_correcta,
                docente_id=DOCENTE_DE_PRUEBA,
            )

        assert len(repo.preguntas) == 5 and p.activa is True

    async def test_editar_sin_cambios_devuelve_la_misma_sin_guardar(self):
        from src.banco_preguntas.use_cases.editar_pregunta import EditarPreguntaUseCase
        from src.banco_preguntas.use_cases.verificar_autorizacion_materia import (
            VerificarAutorizacionMateriaService,
        )
        from tests.unit.inc2._fakes import FakeComisionConsultaPort

        servicio, _, preguntas = await _escenario(1)
        repo = servicio._pregunta_repositorio
        caso = EditarPreguntaUseCase(
            repo,
            VerificarAutorizacionMateriaService(
                servicio._banco_repositorio, FakeComisionConsultaPort(), FakeMateriaRepository()
            ),
            servicio,
        )
        p = preguntas[0]

        devuelta, evento = await caso.execute(
            pregunta_id=p.id,
            metadatos=MetadatosPregunta(
                texto=p.texto,
                unidad_tematica=p.unidad_tematica,
                tema=p.tema,
                dificultad=p.dificultad,
                importancia=p.importancia,
            ),
            respuesta_correcta=p.respuesta_correcta,
            docente_id=DOCENTE_DE_PRUEBA,
        )

        assert devuelta is p and len(repo.preguntas) == 1 and evento.version_anterior_id is None
