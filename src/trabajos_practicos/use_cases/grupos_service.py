"""Abre los grupos de una comisión para un docente de ella y guarda lo que cambia."""

from __future__ import annotations

from src.shared.entities.ports.reloj import Reloj
from src.trabajos_practicos.entities.errors import GrupoNoExiste
from src.trabajos_practicos.entities.grupo import Firma, Grupo
from src.trabajos_practicos.entities.grupos_de_la_comision import GruposDeLaComision
from src.trabajos_practicos.entities.ports.grupo_repository_port import (
    GrupoRepositoryPort,
    LugarDelGrupo,
)
from src.trabajos_practicos.entities.ports.participantes_port import ParticipantesPort
from src.trabajos_practicos.entities.trabajo_practico import TrabajoPractico
from src.trabajos_practicos.use_cases.pedidos import PedidoEnComision, PedidoSobreGrupo
from src.trabajos_practicos.use_cases.permisos import PermisosDeTrabajo


class GruposService:
    """Comprueba los permisos, arma `GruposDeLaComision` y guarda."""

    def __init__(
        self,
        permisos: PermisosDeTrabajo,
        repositorio: GrupoRepositoryPort,
        participantes: ParticipantesPort,
        reloj: Reloj,
    ) -> None:
        """Recibe los permisos, el repositorio, la consulta de participantes y el reloj."""
        self._permisos = permisos
        self._repositorio = repositorio
        self._participantes = participantes
        self._reloj = reloj

    async def para_consultar(self, pedido: PedidoEnComision) -> GruposDeLaComision:
        """Los grupos, aunque la comisión esté cerrada."""
        return await self._reunir(pedido, await self._permisos.para_consultar_en(pedido))

    async def para_modificar(self, pedido: PedidoEnComision) -> GruposDeLaComision:
        """Los grupos de una comisión abierta; otro que quiera cambiarlos espera a este."""
        return await self._reunir(pedido, await self._permisos.para_modificar_en(pedido))

    async def del_grupo(self, pedido: PedidoSobreGrupo) -> GruposDeLaComision:
        """Como `para_modificar`, a partir de uno de sus grupos."""
        grupo_id = pedido.grupo_id
        lugar = await self._repositorio.lugar_de(grupo_id)
        if lugar is None:
            raise GrupoNoExiste(grupo_id)
        return await self.para_modificar(
            PedidoEnComision(pedido.docente_id, lugar.trabajo_id, lugar.comision_id)
        )

    async def guardar(self, *grupos: Grupo) -> None:
        """Guarda los grupos en ese orden."""
        for grupo in grupos:
            await self._repositorio.guardar(grupo)

    async def _reunir(
        self, pedido: PedidoEnComision, trabajo: TrabajoPractico
    ) -> GruposDeLaComision:
        """Busca los grupos y los participantes de la comisión."""
        comision_id = pedido.comision_id
        return GruposDeLaComision(
            trabajo=trabajo,
            comision_id=comision_id,
            participantes=await self._participantes.de_la_comision(comision_id),
            grupos=await self._repositorio.listar(LugarDelGrupo(trabajo.id, comision_id)),
            firma=Firma(pedido.docente_id, self._reloj.ahora()),
        )
