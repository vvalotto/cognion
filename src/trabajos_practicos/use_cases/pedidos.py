"""Lo que un docente pide sobre un trabajo práctico, en un solo objeto."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from src.trabajos_practicos.entities.trabajo_practico import ContenidoDeEntrega


@dataclass(frozen=True)
class PedidoSobreTrabajo:
    """Quién pide y sobre qué trabajo."""

    docente_id: UUID
    trabajo_id: UUID


@dataclass(frozen=True)
class PedidoEnComision(PedidoSobreTrabajo):
    """Lo anterior, en una comisión."""

    comision_id: UUID


@dataclass(frozen=True)
class PedidoDeEntrega(PedidoSobreTrabajo):
    """Lo anterior, con lo que el docente escribió de la entrega."""

    nombre: str
    consigna: str
    criterios: list[str]

    def contenido(self) -> ContenidoDeEntrega:
        """El contenido validado; levanta si falta el nombre o algún criterio."""
        return ContenidoDeEntrega.crear(self.nombre, self.consigna, self.criterios)
