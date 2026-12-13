"""Puerto de consulta de las actividades de período abierto que tuvo una comisión (`US-MF-04b`)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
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
        self, materia_id: UUID, comision_id: UUID, ahora: datetime
    ) -> list[ActividadDeComision]:
        """Actividades de período abierto de `comision_id` que ya terminaron a `ahora` (`US-RT-03`).

        Son las que entran en el resultado final: cerradas a mano o con la fecha de cierre pasada.
        Las abiertas y las programadas no cuentan (nadie pudo rendirlas todavía). De la comisión es
        tenerla entre sus `comisiones_ids` (`US-RT-02`). Las eliminadas (`US-MF-02`) no aparecen.
        Ordenadas por título.
        """
