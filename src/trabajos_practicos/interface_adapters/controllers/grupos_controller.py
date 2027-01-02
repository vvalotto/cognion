"""Controller de los grupos de una comisión y sus integrantes."""

from __future__ import annotations

from src.trabajos_practicos.interface_adapters.presenters.grupos_presenter import (
    GruposSalida,
    presentar_grupos,
)
from src.trabajos_practicos.use_cases.armar_grupos import (
    ArmarGrupoUseCase,
    CambiarDeGrupoUseCase,
    ConsultarGruposUseCase,
    SumarEstudiantesUseCase,
)
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoDeArmar,
    PedidoDeCambioDeGrupo,
    PedidoDeSumar,
    PedidoEnComision,
)


class GruposController:
    """Consulta, arma, suma y cambia de grupo; devuelve siempre todos los grupos."""

    def __init__(
        self,
        consultar: ConsultarGruposUseCase,
        armar: ArmarGrupoUseCase,
        sumar: SumarEstudiantesUseCase,
        cambiar: CambiarDeGrupoUseCase,
    ) -> None:
        """Recibe los casos de uso."""
        self._consultar = consultar
        self._armar = armar
        self._sumar = sumar
        self._cambiar = cambiar

    async def consultar(self, pedido: PedidoEnComision) -> GruposSalida:
        """Los grupos de la comisión."""
        return presentar_grupos(await self._consultar.execute(pedido))

    async def armar(self, pedido: PedidoDeArmar) -> GruposSalida:
        """Arma un grupo; queda último."""
        return presentar_grupos(await self._armar.execute(pedido))

    async def sumar(self, pedido: PedidoDeSumar) -> GruposSalida:
        """Suma estudiantes al grupo."""
        return presentar_grupos(await self._sumar.execute(pedido))

    async def cambiar_de_grupo(self, pedido: PedidoDeCambioDeGrupo) -> GruposSalida:
        """Pasa a un integrante a otro grupo."""
        return presentar_grupos(await self._cambiar.execute(pedido))
