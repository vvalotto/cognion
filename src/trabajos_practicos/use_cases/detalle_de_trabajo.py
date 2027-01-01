"""Completa un trabajo práctico con los datos de otros contextos que muestra la pantalla."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from src.trabajos_practicos.entities.ports.comisiones_port import ComisionesPort, DatosDeComision
from src.trabajos_practicos.entities.ports.materias_port import MateriasPort
from src.trabajos_practicos.entities.trabajo_practico import TrabajoPractico


@dataclass(frozen=True)
class DetalleDeTrabajo:
    """El trabajo, el nombre de su materia y los datos de sus comisiones."""

    trabajo: TrabajoPractico
    materia_nombre: str
    comisiones: dict[UUID, DatosDeComision]


class DetalleDeTrabajoService:
    """Arma el `DetalleDeTrabajo` consultando a Banco e Identidad."""

    def __init__(self, materias: MateriasPort, comisiones: ComisionesPort) -> None:
        """Recibe las consultas de materias y comisiones."""
        self._materias = materias
        self._comisiones = comisiones

    async def armar(self, trabajo: TrabajoPractico) -> DetalleDeTrabajo:
        """Busca el nombre de la materia y cada comisión donde se aplica el trabajo."""
        encontradas = [await self._comisiones.obtener(a.comision_id) for a in trabajo.aplicaciones]
        return DetalleDeTrabajo(
            trabajo=trabajo,
            materia_nombre=await self._materias.nombre_de(trabajo.materia_id) or "",
            comisiones={c.id: c for c in encontradas if c is not None},
        )
