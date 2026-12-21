"""Comprobaciones de la cuenta antes de inscribir o cambiar de comisión (`US-13.3.2`)."""

from __future__ import annotations

from unittest.mock import AsyncMock
from uuid import uuid4

import pytest

from src.identidad.entities.errors import CuentaInactiva, UsuarioNoExiste
from src.identidad.entities.usuario import Usuario
from src.identidad.use_cases.cambiar_por_administrador import CambiarPorAdministradorUseCase
from src.identidad.use_cases.inscribir_por_administrador import InscribirPorAdministradorUseCase
from src.identidad.use_cases.listar_comisiones_de_cuenta import ListarComisionesDeCuentaUseCase
from src.shared.entities.tipo_perfil import TipoPerfil


def _estudiante() -> Usuario:
    return Usuario.crear_estudiante("Ana", "ana@fiuner.edu.ar", "hash")


def _repositorio(usuario) -> AsyncMock:
    repo = AsyncMock()
    repo.obtener_por_id.return_value = usuario
    return repo


def _docente() -> Usuario:
    return Usuario.crear("Luis", "luis@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)


@pytest.mark.parametrize("usuario", [None, _docente()], ids=["inexistente", "docente"])
async def test_solo_se_opera_sobre_la_cuenta_de_un_estudiante(usuario) -> None:
    listar = AsyncMock()

    with pytest.raises(UsuarioNoExiste):
        await ListarComisionesDeCuentaUseCase(_repositorio(usuario), listar).execute(uuid4())

    listar.execute.assert_not_awaited()


async def test_una_cuenta_inactiva_se_lista_pero_no_se_inscribe_ni_se_cambia() -> None:
    usuario = _estudiante()
    usuario.deshabilitar()
    repo = _repositorio(usuario)
    delegado = AsyncMock()

    await ListarComisionesDeCuentaUseCase(repo, delegado).execute(usuario.id)
    with pytest.raises(CuentaInactiva):
        await InscribirPorAdministradorUseCase(repo, delegado).execute(usuario.id, uuid4())
    with pytest.raises(CuentaInactiva):
        await CambiarPorAdministradorUseCase(repo, delegado).execute(usuario.id, uuid4(), uuid4())

    assert delegado.execute.await_count == 1


async def test_delega_con_el_estudiante_y_el_autor() -> None:
    usuario = _estudiante()
    repo = _repositorio(usuario)
    anotarse, cambiar = AsyncMock(), AsyncMock()
    comision, admin = uuid4(), uuid4()

    await InscribirPorAdministradorUseCase(repo, anotarse).execute(usuario.id, comision)
    await CambiarPorAdministradorUseCase(repo, cambiar).execute(usuario.id, comision, admin)

    anotarse.execute.assert_awaited_once_with(usuario.id, comision)
    cambiar.execute.assert_awaited_once_with(usuario.id, comision, admin)
