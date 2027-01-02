from src.banco_preguntas.entities.banco import Banco
from src.banco_preguntas.entities.materia import Materia
from src.banco_preguntas.interface_adapters.controllers.materias_controller import (
    MateriasController,
)
from src.banco_preguntas.interface_adapters.presenters.banco_presenter import MateriaListItemSalida
from src.banco_preguntas.use_cases.activar_materia import ActivarMateriaUseCase
from src.banco_preguntas.use_cases.crear_materia import CrearMateriaUseCase
from src.banco_preguntas.use_cases.editar_materia import EditarMateriaUseCase
from src.banco_preguntas.use_cases.eliminar_materia import EliminarMateriaUseCase
from src.banco_preguntas.use_cases.listar_materias import ListarMateriasUseCase
from tests.unit.inc2._fakes import (
    FakeBancoRepository,
    FakeComisionConsultaPort,
    FakeMateriaRepository,
    FakePreguntaRepository,
    FakeUsoDeMateria,
)


def _controller(materia_repo=None, banco_repo=None, pregunta_repo=None, uso=None):
    materia_repo = materia_repo or FakeMateriaRepository()
    banco_repo = banco_repo or FakeBancoRepository()
    pregunta_repo = pregunta_repo or FakePreguntaRepository()
    comision_consulta = FakeComisionConsultaPort()
    return MateriasController(
        CrearMateriaUseCase(materia_repo, banco_repo),
        ListarMateriasUseCase(materia_repo, banco_repo, pregunta_repo, comision_consulta),
        EditarMateriaUseCase(materia_repo),
        EliminarMateriaUseCase(
            materia_repo, banco_repo, pregunta_repo, comision_consulta, uso or FakeUsoDeMateria()
        ),
        ActivarMateriaUseCase(materia_repo),
    )


class TestMateriasController:
    async def test_crear_materia_delega_al_use_case(self):
        controller = _controller()

        salida = await controller.crear_materia("Gestión de Proyectos")

        assert salida.nombre == "Gestión de Proyectos"
        assert salida.banco_id is not None

    async def test_listar_materias_delega_al_use_case(self):
        materia_repo = FakeMateriaRepository()
        banco_repo = FakeBancoRepository()
        materia = Materia.crear("Ingeniería de Software")
        banco = Banco.crear(materia.id)
        await materia_repo.guardar(materia)
        await banco_repo.guardar(banco)
        controller = _controller(materia_repo=materia_repo, banco_repo=banco_repo)

        resultado = await controller.listar_materias()

        assert resultado == [
            MateriaListItemSalida(
                id=materia.id,
                nombre="Ingeniería de Software",
                banco_id=banco.id,
                cantidad_preguntas_activas=0,
                activa=True,
            )
        ]
