"""Caso de uso: el administrador ve las comisiones de un estudiante (`US-13.3.2`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.ports.usuario_repository_port import UsuarioRepositoryPort
from src.identidad.use_cases._cuenta_de_estudiante import cuenta_de_estudiante
from src.identidad.use_cases.listar_comisiones_para_estudiante import (
    ComisionesParaEstudiante,
    ListarComisionesParaEstudianteUseCase,
)


class ListarComisionesDeCuentaUseCase:
    """Lo mismo que ve el estudiante en «Mis materias», sobre la cuenta que se elige."""

    def __init__(
        self, usuarios: UsuarioRepositoryPort, listar: ListarComisionesParaEstudianteUseCase
    ) -> None:
        """Recibe el repositorio de usuarios y el listado del estudiante."""
        self._usuarios = usuarios
        self._listar = listar

    async def execute(self, usuario_id: UUID) -> ComisionesParaEstudiante:
        """Las tres listas; lanza `UsuarioNoExiste` si no es la cuenta de un estudiante."""
        await cuenta_de_estudiante(self._usuarios, usuario_id)
        return await self._listar.execute(usuario_id)
