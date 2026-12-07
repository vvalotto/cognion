"""Caso de uso: resultado final de una comisión cerrada (`US-MF-04b`, `ADR-038`).

Devuelve la foto del cierre; si todavía no se tomó, calcula y la guarda. Con la comisión cerrada los
datos no cambian, así que el primer pedido produce la misma foto que habría producido el cierre.
"""

from __future__ import annotations

from uuid import UUID

from src.analytics.entities.errors import (
    ComisionNoAutorizada,
    ComisionNoCerrada,
    ComisionNoExiste,
)
from src.analytics.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.analytics.entities.ports.resultado_de_cierre_repository_port import (
    ResultadoDeCierreRepositoryPort,
)
from src.analytics.entities.resultado_de_cierre import ResultadoDeCierre
from src.analytics.use_cases._foto_de_cierre import TomadorDeFoto


class ObtenerResultadoDeCierreUseCase:
    """Entrega la foto del resultado final de una comisión cerrada, tomándola si falta."""

    def __init__(
        self,
        comision_consulta: ComisionConsultaPort,
        tomador: TomadorDeFoto,
        repositorio: ResultadoDeCierreRepositoryPort,
    ) -> None:
        """Recibe la consulta de comisión, quien calcula la foto y el repositorio de fotos."""
        self._comision_consulta = comision_consulta
        self._tomador = tomador
        self._repositorio = repositorio

    async def execute(self, comision_id: UUID, docente_id: UUID) -> ResultadoDeCierre:
        """Foto del cierre vigente de `comision_id`.

        `docente_id` no asignado → `ComisionNoAutorizada` (403); comisión inexistente →
        `ComisionNoExiste` (404); abierta → `ComisionNoCerrada` (409); sin estudiantes →
        `ComisionSinEstudiantes` (422).
        """
        if not await self._comision_consulta.esta_asignado_a_comision(docente_id, comision_id):
            raise ComisionNoAutorizada(comision_id)
        cierre = await self._comision_consulta.obtener_cierre(comision_id)
        if cierre is None:
            raise ComisionNoExiste(comision_id)
        if cierre.cerrada_en is None:
            raise ComisionNoCerrada(comision_id)
        existente = await self._repositorio.obtener(comision_id, cierre.cerrada_en)
        if existente is not None:
            return existente
        return await self._repositorio.guardar(await self._tomador.tomar(cierre, cierre.cerrada_en))
