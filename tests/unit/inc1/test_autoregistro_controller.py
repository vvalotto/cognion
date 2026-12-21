from src.identidad.interface_adapters.controllers.autoregistro_controller import (
    AutoregistroController,
)
from src.identidad.use_cases.autoregistrar_docente import AutoregistrarDocenteUseCase
from src.identidad.use_cases.autoregistrar_estudiante import AutoregistrarEstudianteUseCase
from tests.unit.inc1._fakes import FakePasswordHasher, FakeUsuarioRepository


def _controller() -> AutoregistroController:
    repo, hasher = FakeUsuarioRepository(), FakePasswordHasher()
    return AutoregistroController(
        AutoregistrarDocenteUseCase(repo, hasher), AutoregistrarEstudianteUseCase(repo, hasher)
    )


class TestAutoregistroController:
    async def test_autoregistrar_docente_delega_al_use_case(self):
        salida = await _controller().autoregistrar_docente(
            "Nico", "nico@fiuner.edu.ar", "Password#123x"
        )

        assert salida.email == "nico@fiuner.edu.ar"
        assert salida.tipo_perfil == "docente"

    async def test_autoregistrar_estudiante_delega_al_use_case(self):
        salida = await _controller().autoregistrar_estudiante(
            "Vale", "vale@fiuner.edu.ar", "Password#123x"
        )

        assert salida.email == "vale@fiuner.edu.ar"
        assert salida.tipo_perfil == "estudiante"
