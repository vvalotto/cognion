"""Impide los cambios que afectarían una nota final cerrada (INV-TP-19 e INV-TP-20)."""

from __future__ import annotations

from collections.abc import Collection
from uuid import UUID

from src.trabajos_practicos.entities.errors import NotaFinalCerrada
from src.trabajos_practicos.entities.ports.comisiones_port import ComisionesPort
from src.trabajos_practicos.entities.ports.final_repository_port import (
    FinalRepositoryPort,
    GrupoConFinalCerrada,
)


class GuardaDeNotaFinal:
    """Levanta `NotaFinalCerrada` con los grupos que hay que reabrir primero.

    Se usa con el trabajo ya bloqueado: nadie cierra una nota final mientras tanto.
    """

    def __init__(self, finales: FinalRepositoryPort, comisiones: ComisionesPort) -> None:
        """Recibe el repositorio de evaluaciones finales y la consulta de comisiones."""
        self._finales = finales
        self._comisiones = comisiones

    async def exigir_ninguna(self, trabajo_id: UUID) -> None:
        """Ningún grupo del trabajo la tiene cerrada, en ninguna comisión."""
        cerradas = await self._finales.cerradas(trabajo_id)
        if cerradas:
            raise NotaFinalCerrada([await self._con_comision(grupo) for grupo in cerradas])

    async def exigir_ninguna_en(self, trabajo_id: UUID, comision_id: UUID) -> None:
        """Ningún grupo de esa comisión la tiene cerrada."""
        cerradas = await self._finales.cerradas(trabajo_id)
        _exigir([g for g in cerradas if g.comision_id == comision_id])

    async def exigir_abiertas(self, trabajo_id: UUID, grupos: Collection[UUID]) -> None:
        """Ninguno de esos grupos la tiene cerrada."""
        cerradas = await self._finales.cerradas(trabajo_id)
        _exigir([g for g in cerradas if g.grupo_id in grupos])

    async def _con_comision(self, grupo: GrupoConFinalCerrada) -> str:
        """El nombre del grupo, con el horario de su comisión."""
        comision = await self._comisiones.obtener(grupo.comision_id)
        horario = "" if comision is None else f" ({comision.horario})"
        return f"Grupo {grupo.numero}{horario}"


def _exigir(cerradas: list[GrupoConFinalCerrada]) -> None:
    """Levanta si hay alguno."""
    if cerradas:
        raise NotaFinalCerrada([f"Grupo {grupo.numero}" for grupo in cerradas])
