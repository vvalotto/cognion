import uuid
from datetime import UTC, datetime, timedelta

import pytest

from src.identidad.entities.errors import (
    EmailYaRegistrado,
    InvitacionInvalida,
    InvitacionVencida,
    InvitacionYaUsada,
    PasswordDemasiadoCorta,
)
from src.identidad.entities.eventos import InvitacionAceptada, UsuarioRegistrado
from src.identidad.entities.invitacion import Invitacion
from src.identidad.entities.usuario import Estudiante, Usuario
from src.identidad.use_cases.alta_de_estudiante import AltaDeEstudiante
from src.identidad.use_cases.registrar_estudiante import RegistrarEstudianteUseCase
from tests._estudiantes import estudiante_en
from tests.unit.inc1._fakes import (
    FakeInscripcionRepository,
    FakeInvitacionRepository,
    FakePasswordHasher,
    FakeUsuarioRepository,
    comision_repo_para,
)


class TestRegistrarEstudianteUseCase:
    async def test_registra_estudiante_con_invitacion_vigente(self):
        invitacion_repo = FakeInvitacionRepository()
        usuario_repo = FakeUsuarioRepository()
        hasher = FakePasswordHasher()
        comision_id = uuid.uuid4()
        invitacion = Invitacion.crear(comision_id, uuid.uuid4())
        await invitacion_repo.guardar(invitacion)
        inscripciones = FakeInscripcionRepository()

        use_case = RegistrarEstudianteUseCase(
            invitacion_repo,
            usuario_repo,
            hasher,
            comision_repo_para(comision_id),
            AltaDeEstudiante(usuario_repo, inscripciones),
        )
        usuario, evento_invitacion, evento_usuario = await use_case.execute(
            invitacion.token, "Nico", "nico@fiuner.edu.ar", "Password#123x"
        )

        assert isinstance(usuario.perfil, Estudiante)
        assert list(inscripciones.inscripciones) == [(usuario.id, comision_id)]
        assert usuario.password_hash == hasher.hash("Password#123x")
        assert usuario.id in usuario_repo.usuarios

        assert isinstance(evento_invitacion, InvitacionAceptada)
        assert evento_invitacion.usuario_id == usuario.id
        assert evento_invitacion.comision_id == comision_id
        assert isinstance(evento_usuario, UsuarioRegistrado)
        assert evento_usuario.usuario_id == usuario.id
        assert evento_usuario.comision_id == comision_id

    async def test_marca_la_invitacion_como_usada(self):
        invitacion_repo = FakeInvitacionRepository()
        usuario_repo = FakeUsuarioRepository()
        hasher = FakePasswordHasher()
        comision_id = uuid.uuid4()
        invitacion = Invitacion.crear(comision_id, uuid.uuid4())
        await invitacion_repo.guardar(invitacion)

        use_case = RegistrarEstudianteUseCase(
            invitacion_repo,
            usuario_repo,
            hasher,
            comision_repo_para(comision_id),
            AltaDeEstudiante(usuario_repo, FakeInscripcionRepository()),
        )
        await use_case.execute(invitacion.token, "Nico", "nico@fiuner.edu.ar", "Password#123x")

        assert invitacion_repo.invitaciones[invitacion.id].usada_en is not None

    async def test_rechaza_email_ya_registrado_sin_consumir_la_invitacion(self):
        invitacion_repo = FakeInvitacionRepository()
        usuario_repo = FakeUsuarioRepository()
        hasher = FakePasswordHasher()
        comision_id = uuid.uuid4()
        invitacion = Invitacion.crear(comision_id, uuid.uuid4())
        await invitacion_repo.guardar(invitacion)
        usuario_repo.usuarios[uuid.uuid4()] = _usuario_con_email("nico@fiuner.edu.ar")

        use_case = RegistrarEstudianteUseCase(
            invitacion_repo,
            usuario_repo,
            hasher,
            comision_repo_para(comision_id),
            AltaDeEstudiante(usuario_repo, FakeInscripcionRepository()),
        )

        with pytest.raises(EmailYaRegistrado):
            await use_case.execute(invitacion.token, "Nico", "nico@fiuner.edu.ar", "Password#123x")

        assert invitacion_repo.invitaciones[invitacion.id].usada_en is None

    async def test_rechaza_token_inexistente(self):
        invitacion_repo = FakeInvitacionRepository()
        usuario_repo = FakeUsuarioRepository()
        hasher = FakePasswordHasher()
        use_case = RegistrarEstudianteUseCase(
            invitacion_repo,
            usuario_repo,
            hasher,
            comision_repo_para(),
            AltaDeEstudiante(usuario_repo, FakeInscripcionRepository()),
        )

        with pytest.raises(InvitacionInvalida):
            await use_case.execute(
                "token-inexistente", "Nico", "nico@fiuner.edu.ar", "Password#123x"
            )

        assert usuario_repo.usuarios == {}

    async def test_rechaza_invitacion_vencida(self):
        invitacion_repo = FakeInvitacionRepository()
        usuario_repo = FakeUsuarioRepository()
        hasher = FakePasswordHasher()
        comision_id = uuid.uuid4()
        invitacion = Invitacion.crear(comision_id, uuid.uuid4())
        invitacion.expira_en = datetime.now(UTC) - timedelta(days=1)
        await invitacion_repo.guardar(invitacion)

        use_case = RegistrarEstudianteUseCase(
            invitacion_repo,
            usuario_repo,
            hasher,
            comision_repo_para(comision_id),
            AltaDeEstudiante(usuario_repo, FakeInscripcionRepository()),
        )

        with pytest.raises(InvitacionVencida):
            await use_case.execute(invitacion.token, "Nico", "nico@fiuner.edu.ar", "Password#123x")

        assert usuario_repo.usuarios == {}

    async def test_rechaza_invitacion_ya_usada(self):
        invitacion_repo = FakeInvitacionRepository()
        usuario_repo = FakeUsuarioRepository()
        hasher = FakePasswordHasher()
        comision_id = uuid.uuid4()
        invitacion = Invitacion.crear(comision_id, uuid.uuid4())
        invitacion.aceptar(datetime.now(UTC))
        await invitacion_repo.guardar(invitacion)

        use_case = RegistrarEstudianteUseCase(
            invitacion_repo,
            usuario_repo,
            hasher,
            comision_repo_para(comision_id),
            AltaDeEstudiante(usuario_repo, FakeInscripcionRepository()),
        )

        with pytest.raises(InvitacionYaUsada):
            await use_case.execute(invitacion.token, "Nico", "nico@fiuner.edu.ar", "Password#123x")

        assert usuario_repo.usuarios == {}

    async def test_rechaza_password_debil_sin_consumir_la_invitacion(self):
        """Gap cerrado en US-ADJ-36: antes de esta US, este flujo no validaba INV-ID-11."""
        invitacion_repo = FakeInvitacionRepository()
        usuario_repo = FakeUsuarioRepository()
        hasher = FakePasswordHasher()
        comision_id = uuid.uuid4()
        invitacion = Invitacion.crear(comision_id, uuid.uuid4())
        await invitacion_repo.guardar(invitacion)

        use_case = RegistrarEstudianteUseCase(
            invitacion_repo,
            usuario_repo,
            hasher,
            comision_repo_para(comision_id),
            AltaDeEstudiante(usuario_repo, FakeInscripcionRepository()),
        )

        with pytest.raises(PasswordDemasiadoCorta):
            await use_case.execute(invitacion.token, "Nico", "nico@fiuner.edu.ar", "abc123")

        assert usuario_repo.usuarios == {}
        assert invitacion_repo.invitaciones[invitacion.id].usada_en is None


def _usuario_con_email(email: str) -> Usuario:
    return estudiante_en("Otro", email, "hash", uuid.uuid4())
