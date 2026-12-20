"""Caso de uso: el administrador cambia de comisión a un estudiante (`US-13.3.2`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.ports.usuario_repository_port import UsuarioRepositoryPort
from src.identidad.use_cases._cuenta_de_estudiante import exigir_estudiante_activo
from src.identidad.use_cases.cambiar_de_comision import CambiarDeComisionUseCase


class CambiarPorAdministradorUseCase:
    """Comprueba la cuenta y cambia de comisión dejando al administrador como autor."""

    def __init__(self, usuarios: UsuarioRepositoryPort, cambiar: CambiarDeComisionUseCase) -> None:
        """Recibe el repositorio de usuarios y el caso de uso de cambiar de comisión."""
        self._usuarios = usuarios
        self._cambiar = cambiar

    async def execute(self, usuario_id: UUID, comision_id: UUID, por: UUID) -> UUID:
        """Cambia al estudiante a `comision_id` y devuelve ese id."""
        await exigir_estudiante_activo(self._usuarios, usuario_id)
        return await self._cambiar.execute(usuario_id, comision_id, por)
