import pytest

from src.identidad.entities.errors import EmailYaRegistrado, PasswordDemasiadoCorta
from src.identidad.entities.eventos import UsuarioAutoregistrado
from src.identidad.entities.usuario import Estudiante
from src.identidad.use_cases.autoregistrar_estudiante import AutoregistrarEstudianteUseCase
from tests.unit.inc1._fakes import FakePasswordHasher, FakeUsuarioRepository


def _caso() -> tuple[AutoregistrarEstudianteUseCase, FakeUsuarioRepository]:
    repo = FakeUsuarioRepository()
    return AutoregistrarEstudianteUseCase(repo, FakePasswordHasher()), repo


class TestAutoregistrarEstudianteUseCase:
    async def test_crea_un_estudiante_activo_y_sin_inscripciones(self):
        caso, repo = _caso()

        usuario, evento = await caso.execute("Ana", "ana@fiuner.edu.ar", "ClaveSegura#1")

        assert usuario.password_hash == "hashed:ClaveSegura#1"
        assert isinstance(usuario.perfil, Estudiante)
        assert usuario.perfil == Estudiante(id=usuario.id)
        assert usuario.bloqueada is False
        assert isinstance(evento, UsuarioAutoregistrado)
        assert evento.usuario_id == usuario.id
        assert repo.usuarios[usuario.id] is usuario

    async def test_rechaza_email_duplicado(self):
        caso, repo = _caso()
        await caso.execute("Ana", "ana@fiuner.edu.ar", "Clave#Segura1")

        with pytest.raises(EmailYaRegistrado):
            await caso.execute("Otra", "ana@fiuner.edu.ar", "Clave#Segura2")

        assert len(repo.usuarios) == 1

    async def test_rechaza_password_debil_sin_crear_el_usuario(self):
        caso, repo = _caso()

        with pytest.raises(PasswordDemasiadoCorta):
            await caso.execute("Ana", "ana@fiuner.edu.ar", "abc123")

        assert repo.usuarios == {}
