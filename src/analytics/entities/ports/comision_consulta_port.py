"""Puerto de consulta de `Comision` y su roster de estudiantes, dueña de BC Identidad.

Comunicación entre BCs solo por puertos definidos en `entities/ports/` (CLAUDE.md) — este
puerto evita que Analytics importe directamente ningún módulo de `src/identidad/`. Copia
propia del BC con DTOs propios, mismo criterio que
`src/analytics/entities/ports/evaluacion_desempeno_consulta_port.py` (`US-4.2.2`).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.analytics.entities.resultado_de_cierre import EncabezadoDeCierre


@dataclass(frozen=True)
class ComisionResumen:
    """Representación mínima de una `Comision` ajena a Analytics."""

    id: UUID
    horario: str


@dataclass(frozen=True)
class EstudianteResumen:
    """Representación mínima de un `Usuario` con rol Estudiante ajeno a Analytics."""

    id: UUID
    nombre: str


@dataclass(frozen=True)
class CierreDeComision:
    """Datos de una comisión que importan al resultado final (`US-MF-04b`).

    `cerrada_en` y `cerrada_por_nombre` son `None` si la comisión está abierta.
    """

    comision_id: UUID
    materia_id: UUID
    horario: str
    cerrada_en: datetime | None
    cerrada_por_nombre: str | None

    def encabezado(self, materia_nombre: str) -> EncabezadoDeCierre:
        """Lo que el reporte dice de la comisión en su cabecera."""
        return EncabezadoDeCierre(
            materia_nombre=materia_nombre,
            horario=self.horario,
            cerrada_por_nombre=self.cerrada_por_nombre or "—",
        )


class ComisionConsultaPort(ABC):
    """Operaciones de consulta requeridas sobre `Comision` de BC Identidad."""

    @abstractmethod
    async def listar_comisiones_por_materia(self, materia_id: UUID) -> list[ComisionResumen]:
        """Lista las comisiones de una materia. Materia sin comisiones → lista vacía."""
        ...

    @abstractmethod
    async def listar_estudiantes(self, comision_id: UUID) -> list[EstudianteResumen]:
        """Lista los estudiantes inscriptos en una comisión. Sin inscriptos → lista vacía."""
        ...

    @abstractmethod
    async def esta_asignado_a_materia(self, docente_id: UUID, materia_id: UUID) -> bool:
        """Indica si el docente tiene al menos una comisión asignada en esa materia (`US-ADJ-57`).

        Nivel de autorización usado por los informes que no reciben `comision_id`, o cuando
        `comision_id` viene en `None` — mismo criterio que Actividad Evaluativa.
        """
        ...

    @abstractmethod
    async def esta_asignado_a_comision(self, docente_id: UUID, comision_id: UUID) -> bool:
        """Indica si el docente está asignado a esa comisión puntual (`US-ADJ-57`).

        Nivel de autorización usado por los informes que acotan a una `comision_id` concreta.
        """
        ...

    @abstractmethod
    async def comisiones_del_docente(self, docente_id: UUID, materia_id: UUID) -> frozenset[UUID]:
        """Comisiones de la materia asignadas al docente, cerradas incluidas (`US-13.1.2`)."""
        ...

    @abstractmethod
    async def estudiante_estuvo_en(self, estudiante_id: UUID, comision_id: UUID) -> bool:
        """Indica si el estudiante tiene o tuvo una inscripción en esa comisión (`US-13.1.2`)."""
        ...

    @abstractmethod
    async def obtener_cierre(self, comision_id: UUID) -> CierreDeComision | None:
        """Estado de cierre de la comisión, o `None` si no existe (`US-MF-04b`)."""
        ...
