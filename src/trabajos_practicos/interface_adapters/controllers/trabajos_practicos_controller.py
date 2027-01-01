"""Controller del trabajo práctico: definirlo, consultarlo y cambiarlo."""

from __future__ import annotations

from uuid import UUID

from src.trabajos_practicos.interface_adapters.presenters.trabajo_practico_presenter import (
    TrabajoPracticoResumenSalida,
    TrabajoPracticoSalida,
    presentar_detalle,
    presentar_resumen,
)
from src.trabajos_practicos.use_cases.cambiar_trabajo_practico import CambiarTrabajoPracticoUseCase
from src.trabajos_practicos.use_cases.consultar_trabajos_practicos import (
    ListarTrabajosPracticosUseCase,
    ObtenerTrabajoPracticoUseCase,
)
from src.trabajos_practicos.use_cases.definir_trabajo_practico import DefinirTrabajoPracticoUseCase
from src.trabajos_practicos.use_cases.detalle_de_trabajo import DetalleDeTrabajoService
from src.trabajos_practicos.use_cases.pedidos import PedidoSobreTrabajo


class TrabajosPracticosController:
    """Adapta los pedidos HTTP a los casos de uso del trabajo y presenta el resultado."""

    def __init__(
        self,
        definir: DefinirTrabajoPracticoUseCase,
        listar: ListarTrabajosPracticosUseCase,
        obtener: ObtenerTrabajoPracticoUseCase,
        cambiar: CambiarTrabajoPracticoUseCase,
        detalle: DetalleDeTrabajoService,
    ) -> None:
        """Recibe los casos de uso y el servicio que completa el detalle."""
        self._definir = definir
        self._listar = listar
        self._obtener = obtener
        self._cambiar = cambiar
        self._detalle = detalle

    async def definir(
        self, docente_id: UUID, comision_id: UUID, nombre: str
    ) -> TrabajoPracticoSalida:
        """Define el trabajo de una comisión."""
        trabajo = await self._definir.execute(docente_id, comision_id, nombre)
        return presentar_detalle(await self._detalle.armar(trabajo))

    async def listar(
        self, docente_id: UUID, comision_id: UUID | None, materia_id: UUID | None
    ) -> list[TrabajoPracticoResumenSalida]:
        """Lista los trabajos de una comisión o de una materia."""
        trabajos = await self._listar.execute(docente_id, comision_id, materia_id)
        return [presentar_resumen(trabajo) for trabajo in trabajos]

    async def obtener(self, pedido: PedidoSobreTrabajo) -> TrabajoPracticoSalida:
        """El trabajo completo."""
        trabajo = await self._obtener.execute(pedido)
        return presentar_detalle(await self._detalle.armar(trabajo))

    async def cambiar(
        self,
        pedido: PedidoSobreTrabajo,
        nombre: str | None,
        pesos: tuple[int, int, int] | None,
    ) -> TrabajoPracticoSalida:
        """Cambia el nombre, los pesos o ambos."""
        trabajo = await self._cambiar.execute(pedido, nombre, pesos)
        return presentar_detalle(await self._detalle.armar(trabajo))
