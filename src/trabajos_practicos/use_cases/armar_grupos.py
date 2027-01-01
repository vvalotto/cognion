"""Casos de uso sobre los integrantes: consultar, armar, sumar y cambiar de grupo (`RF-28`)."""

from __future__ import annotations

from src.trabajos_practicos.entities.grupos_de_la_comision import GruposDeLaComision
from src.trabajos_practicos.use_cases.grupos_service import GruposService
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoDeArmar,
    PedidoDeCambioDeGrupo,
    PedidoDeSumar,
    PedidoEnComision,
)


class ConsultarGruposUseCase:
    """Los grupos de una comisión y quiénes no tienen."""

    def __init__(self, grupos: GruposService) -> None:
        """Recibe el servicio de grupos."""
        self._grupos = grupos

    async def execute(self, pedido: PedidoEnComision) -> GruposDeLaComision:
        """Devuelve los grupos, para un docente de la comisión."""
        return await self._grupos.para_consultar(pedido)


class ArmarGrupoUseCase:
    """Arma un grupo con estudiantes que no tienen uno."""

    def __init__(self, grupos: GruposService) -> None:
        """Recibe el servicio de grupos."""
        self._grupos = grupos

    async def execute(self, pedido: PedidoDeArmar) -> GruposDeLaComision:
        """Arma el grupo; queda último en la lista."""
        grupos = await self._grupos.para_modificar(pedido)
        await self._grupos.guardar(grupos.armar(pedido.estudiantes))
        return grupos


class SumarEstudiantesUseCase:
    """Suma estudiantes sin grupo a uno ya armado."""

    def __init__(self, grupos: GruposService) -> None:
        """Recibe el servicio de grupos."""
        self._grupos = grupos

    async def execute(self, pedido: PedidoDeSumar) -> GruposDeLaComision:
        """Suma a los estudiantes al grupo del pedido."""
        grupos = await self._grupos.del_grupo(pedido)
        await self._grupos.guardar(grupos.sumar(pedido.grupo_id, pedido.estudiantes))
        return grupos


class CambiarDeGrupoUseCase:
    """Pasa a un integrante a otro grupo de la misma comisión."""

    def __init__(self, grupos: GruposService) -> None:
        """Recibe el servicio de grupos."""
        self._grupos = grupos

    async def execute(self, pedido: PedidoDeCambioDeGrupo) -> GruposDeLaComision:
        """Guarda primero el grupo que deja: en la base nadie figura en dos a la vez."""
        grupos = await self._grupos.del_grupo(pedido)
        origen, destino = grupos.cambiar_de_grupo(*pedido.movimiento())
        await self._grupos.guardar(origen, destino)
        return grupos
