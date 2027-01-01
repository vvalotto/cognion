"""Casos de uso sobre los integrantes: consultar, armar, sumar y cambiar de grupo (`RF-28`)."""

from __future__ import annotations

from src.trabajos_practicos.entities.grupos_de_la_comision import GruposDeLaComision
from src.trabajos_practicos.entities.ports.final_repository_port import FinalRepositoryPort
from src.trabajos_practicos.use_cases.grupos_service import GruposService
from src.trabajos_practicos.use_cases.guarda_de_nota_final import GuardaDeNotaFinal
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

    def __init__(self, grupos: GruposService, guarda: GuardaDeNotaFinal) -> None:
        """Recibe el servicio de grupos y la guarda de las notas finales."""
        self._grupos = grupos
        self._guarda = guarda

    async def execute(self, pedido: PedidoDeSumar) -> GruposDeLaComision:
        """Los suma; levanta `NotaFinalCerrada` si el grupo ya la tiene."""
        grupos = await self._grupos.del_grupo(pedido)
        await self._guarda.exigir_abiertas(grupos.trabajo.id, [pedido.grupo_id])
        await self._grupos.guardar(grupos.sumar(pedido.grupo_id, pedido.estudiantes))
        return grupos


class CambiarDeGrupoUseCase:
    """Pasa a un integrante a otro grupo de la misma comisión."""

    def __init__(
        self, grupos: GruposService, finales: FinalRepositoryPort, guarda: GuardaDeNotaFinal
    ) -> None:
        """Recibe el servicio de grupos, las evaluaciones finales y su guarda."""
        self._grupos = grupos
        self._finales = finales
        self._guarda = guarda

    async def execute(self, pedido: PedidoDeCambioDeGrupo) -> GruposDeLaComision:
        """Lo pasa con su oral; levanta `NotaFinalCerrada` si alguno de los dos grupos la tiene.

        Guarda primero el grupo que deja: en la base nadie figura en dos a la vez.
        """
        grupos = await self._grupos.del_grupo(pedido)
        origen, destino = grupos.cambiar_de_grupo(*pedido.movimiento())
        ids = [origen.id, destino.id]
        await self._guarda.exigir_abiertas(grupos.trabajo.id, ids)
        await self._grupos.guardar(origen, destino)
        finales = await self._finales.listar(ids)
        finales[destino.id].recibir(pedido.estudiante_id, finales[origen.id], grupos.firma)
        for grupo_id in ids:
            await self._finales.guardar(finales[grupo_id])
        return grupos
