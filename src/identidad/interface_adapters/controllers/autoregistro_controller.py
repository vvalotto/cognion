"""Controller de la API para el autoregistro de cuentas sin invitación (`US-13.2.1`)."""

from __future__ import annotations

from src.identidad.interface_adapters.presenters.identidad_presenter import (
    AutoregistroSalida,
    presentar_autoregistro,
)
from src.identidad.use_cases.autoregistrar_docente import AutoregistrarDocenteUseCase
from src.identidad.use_cases.autoregistrar_estudiante import AutoregistrarEstudianteUseCase


class AutoregistroController:
    """Adapta requests HTTP a los casos de uso de autoregistro."""

    def __init__(
        self,
        autoregistrar_docente: AutoregistrarDocenteUseCase,
        autoregistrar_estudiante: AutoregistrarEstudianteUseCase,
    ) -> None:
        """Recibe los casos de uso de autoregistro."""
        self._autoregistrar_docente = autoregistrar_docente
        self._autoregistrar_estudiante = autoregistrar_estudiante

    async def autoregistrar_docente(
        self, nombre: str, email: str, password: str
    ) -> AutoregistroSalida:
        """Delega el autoregistro de Docente en el caso de uso correspondiente."""
        usuario, _evento = await self._autoregistrar_docente.execute(nombre, email, password)
        return presentar_autoregistro(usuario)

    async def autoregistrar_estudiante(
        self, nombre: str, email: str, password: str
    ) -> AutoregistroSalida:
        """Delega el autoregistro de Estudiante en el caso de uso correspondiente."""
        usuario, _evento = await self._autoregistrar_estudiante.execute(nombre, email, password)
        return presentar_autoregistro(usuario)
