"""Puerto de consulta de las actividades de período abierto que tuvo una comisión (`US-MF-04b`)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True)
class ActividadDeComision:
    """Una actividad de período abierto visible a una comisión."""

    id: UUID
    titulo: str


class ActividadesDeComisionConsultaPort(ABC):
    """Consulta de solo lectura sobre las actividades de período abierto de Actividad Evaluativa."""

    @abstractmethod
    async def listar_actividades_de_comision(
        self, materia_id: UUID, comision_id: UUID
    ) -> list[ActividadDeComision]:
        """Actividades de período abierto visibles a `comision_id`, en cualquier estado.

        No mira si están vigentes ahora: el resultado final cuenta todas las que la comisión tuvo.
        Visible es tener a `comision_id` entre sus `comisiones_ids` (`US-RT-02`). Las eliminadas (`US-MF-02`) no
        aparecen. Ordenadas por título.
        """
