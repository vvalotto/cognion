"""Foto del resultado final de una comisión al cerrarse (`US-MF-04b`, `ADR-038`).

Valor inmutable: una vez guardada no se modifica ni se borra. Lleva todo lo que el reporte necesita
—incluido el encabezado— para regenerarse idéntico aunque después cambien los nombres o el criterio.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from src.analytics.entities.calculo.parametros import ParametrosDeCalculo


@dataclass(frozen=True)
class FilaDeResultado:
    """Resultado de un estudiante; cada componente es `None` si no existe para la comisión."""

    estudiante_id: UUID
    nombre: str
    evaluaciones: Decimal | None
    en_vivo: Decimal | None
    final: Decimal | None


@dataclass(frozen=True)
class ActividadConsiderada:
    """Una actividad de período abierto que entró en el promedio de evaluaciones."""

    id: UUID
    titulo: str


@dataclass(frozen=True)
class SesionConsiderada:
    """Una sesión en vivo cuyos puntos entraron en el componente en vivo."""

    id: UUID
    finalizada_en: datetime


@dataclass(frozen=True)
class EncabezadoDeCierre:
    """Lo que el reporte dice de la comisión, congelado al tomar la foto."""

    materia_nombre: str
    horario: str
    cerrada_por_nombre: str


@dataclass(frozen=True)
class ResultadoDeCierre:
    """Foto del resultado final de una comisión para un cierre (`comision_id`, `cerrada_en`)."""

    id: UUID
    comision_id: UUID
    cerrada_en: datetime
    politica_id: str
    parametros: ParametrosDeCalculo
    calculado_en: datetime
    encabezado: EncabezadoDeCierre
    actividades: tuple[ActividadConsiderada, ...]
    sesiones: tuple[SesionConsiderada, ...]
    filas: tuple[FilaDeResultado, ...]
