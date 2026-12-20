"""Controller de las inscripciones gestionadas por el administrador (`US-13.3.2`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.interface_adapters.presenters.inscripcion_presenter import (
    ComisionesParaEstudianteSalida,
    InscripcionSalida,
    presentar_comisiones,
)
from src.identidad.use_cases.cambiar_por_administrador import CambiarPorAdministradorUseCase
from src.identidad.use_cases.inscribir_por_administrador import InscribirPorAdministradorUseCase
from src.identidad.use_cases.listar_comisiones_de_cuenta import ListarComisionesDeCuentaUseCase


class InscripcionesDeCuentaController:
    """Adapta requests HTTP a ver, inscribir y cambiar de comisión sobre una cuenta."""

    def __init__(
        self,
        listar: ListarComisionesDeCuentaUseCase,
        inscribir: InscribirPorAdministradorUseCase,
        cambiar: CambiarPorAdministradorUseCase,
    ) -> None:
        """Recibe los tres casos de uso."""
        self._listar = listar
        self._inscribir = inscribir
        self._cambiar = cambiar

    async def listar(self, usuario_id: UUID) -> ComisionesParaEstudianteSalida:
        """Qué cursa, en qué se lo puede inscribir y qué cursó."""
        return presentar_comisiones(await self._listar.execute(usuario_id))

    async def inscribir(self, usuario_id: UUID, comision_id: UUID) -> InscripcionSalida:
        """Inscribe al estudiante en la comisión."""
        return InscripcionSalida(await self._inscribir.execute(usuario_id, comision_id))

    async def cambiar(self, usuario_id: UUID, comision_id: UUID, por: UUID) -> InscripcionSalida:
        """Pasa al estudiante a la comisión de destino."""
        return InscripcionSalida(await self._cambiar.execute(usuario_id, comision_id, por))
