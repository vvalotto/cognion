"""Casos de uso de consulta: el listado y el detalle de los trabajos prácticos."""

from __future__ import annotations

from uuid import UUID

from src.trabajos_practicos.entities.errors import FiltroInvalido
from src.trabajos_practicos.entities.ports.trabajo_practico_repository_port import (
    TrabajoPracticoRepositoryPort,
)
from src.trabajos_practicos.entities.trabajo_practico import TrabajoPractico
from src.trabajos_practicos.use_cases.pedidos import PedidoSobreTrabajo
from src.trabajos_practicos.use_cases.permisos import PermisosDeComision, PermisosDeTrabajo


class ListarTrabajosPracticosUseCase:
    """Los trabajos de una comisión (ninguno o uno) o los de una materia."""

    def __init__(
        self, repositorio: TrabajoPracticoRepositoryPort, permisos: PermisosDeComision
    ) -> None:
        """Recibe el repositorio y los permisos."""
        self._repositorio = repositorio
        self._permisos = permisos

    async def execute(
        self, docente_id: UUID, comision_id: UUID | None, materia_id: UUID | None
    ) -> list[TrabajoPractico]:
        """Lista según el filtro; levanta `FiltroInvalido` si no hay uno y solo uno."""
        if comision_id is not None and materia_id is None:
            await self._permisos.comision_del_docente(docente_id, comision_id)
            trabajo = await self._repositorio.obtener_de_la_comision(comision_id)
            return [] if trabajo is None else [trabajo]
        if materia_id is not None and comision_id is None:
            await self._permisos.exigir_docente_de_la_materia(docente_id, materia_id)
            return await self._repositorio.listar_de_la_materia(materia_id)
        raise FiltroInvalido()


class ObtenerTrabajoPracticoUseCase:
    """El detalle de un trabajo, para un docente de la materia."""

    def __init__(self, permisos: PermisosDeTrabajo) -> None:
        """Recibe los permisos."""
        self._permisos = permisos

    async def execute(self, pedido: PedidoSobreTrabajo) -> TrabajoPractico:
        """Devuelve el trabajo, o levanta si no existe o no le corresponde."""
        return await self._permisos.para_consultar(pedido)
