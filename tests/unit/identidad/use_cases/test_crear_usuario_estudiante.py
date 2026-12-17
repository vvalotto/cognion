"""Alta directa de un estudiante por el administrador, sin inscripciones (`US-13.2.1`)."""

from __future__ import annotations

import pytest

from src.identidad.entities.errors import EmailYaRegistrado, PasswordDemasiadoCorta
from src.identidad.entities.usuario import Estudiante
from src.identidad.use_cases.crear_usuario import CrearUsuarioUseCase
from src.shared.entities.tipo_perfil import TipoPerfil
from tests.unit.inc1._fakes import FakePasswordHasher, FakeUsuarioRepository

CLAVE = "Segura-Clave-2026!"


async def test_crea_un_estudiante_sin_inscripciones() -> None:
    repo = FakeUsuarioRepository()

    usuario, evento = await CrearUsuarioUseCase(repo, FakePasswordHasher()).execute(
        "Ana", "ana@fiuner.edu.ar", CLAVE, TipoPerfil.ESTUDIANTE
    )

    assert usuario.tipo_perfil is TipoPerfil.ESTUDIANTE
    assert usuario.perfil == Estudiante(id=usuario.id)
    assert evento.tipo_perfil == "estudiante"
    assert repo.usuarios[usuario.id] is usuario


async def test_rechaza_un_correo_en_uso() -> None:
    caso = CrearUsuarioUseCase(FakeUsuarioRepository(), FakePasswordHasher())
    await caso.execute("Ana", "ana@fiuner.edu.ar", CLAVE, TipoPerfil.ESTUDIANTE)

    with pytest.raises(EmailYaRegistrado):
        await caso.execute("Otra", "ana@fiuner.edu.ar", CLAVE, TipoPerfil.ESTUDIANTE)


async def test_rechaza_una_clave_debil_sin_crear_la_cuenta() -> None:
    repo = FakeUsuarioRepository()

    with pytest.raises(PasswordDemasiadoCorta):
        await CrearUsuarioUseCase(repo, FakePasswordHasher()).execute(
            "Ana", "ana@fiuner.edu.ar", "corta", TipoPerfil.ESTUDIANTE
        )

    assert repo.usuarios == {}
