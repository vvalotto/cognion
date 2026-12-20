"""Caso de uso: el administrador inscribe a un estudiante en una comisión (`US-13.3.2`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.ports.usuario_repository_port import UsuarioRepositoryPort
from src.identidad.use_cases._cuenta_de_estudiante import exigir_estudiante_activo
from src.identidad.use_cases.anotarse_en_comision import AnotarseEnComisionUseCase


class InscribirPorAdministradorUseCase:
    """Comprueba la cuenta y aplica las mismas reglas que al anotarse."""

    def __init__(
        self, usuarios: UsuarioRepositoryPort, anotarse: AnotarseEnComisionUseCase
    ) -> None:
        """Recibe el repositorio de usuarios y el caso de uso de anotarse."""
        self._usuarios = usuarios
        self._anotarse = anotarse

    async def execute(self, usuario_id: UUID, comision_id: UUID) -> UUID:
        """Inscribe al estudiante y devuelve el id de la comisión.

        Además de lo que rechaza anotarse, lanza `UsuarioNoExiste` si la cuenta no es de un
        estudiante y `CuentaInactiva` si está dada de baja.
        """
        await exigir_estudiante_activo(self._usuarios, usuario_id)
        return await self._anotarse.execute(usuario_id, comision_id)
