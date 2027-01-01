"""Caso de uso: definir el trabajo práctico de una comisión."""

from __future__ import annotations

from uuid import UUID

from src.shared.entities.ports.reloj import Reloj
from src.trabajos_practicos.entities.ports.trabajo_practico_repository_port import (
    TrabajoPracticoRepositoryPort,
)
from src.trabajos_practicos.entities.trabajo_practico import TrabajoPractico
from src.trabajos_practicos.use_cases.permisos import PermisosDeComision


class DefinirTrabajoPracticoUseCase:
    """Crea un trabajo práctico sin entregas y lo aplica a la comisión indicada."""

    def __init__(
        self, repositorio: TrabajoPracticoRepositoryPort, permisos: PermisosDeComision, reloj: Reloj
    ) -> None:
        """Recibe el repositorio, los permisos y el reloj."""
        self._repositorio = repositorio
        self._permisos = permisos
        self._reloj = reloj

    async def execute(self, docente_id: UUID, comision_id: UUID, nombre: str) -> TrabajoPractico:
        """Define el trabajo; la unicidad por comisión la asegura el repositorio (INV-TP-16)."""
        comision = await self._permisos.comision_del_docente(docente_id, comision_id)
        comision.exigir_que_admita_cambios(comision.materia_id)
        trabajo = TrabajoPractico.definir(
            comision.materia_id, nombre, docente_id, self._reloj.ahora()
        )
        trabajo.aplicar_a(comision_id)
        await self._repositorio.guardar(trabajo)
        return trabajo
