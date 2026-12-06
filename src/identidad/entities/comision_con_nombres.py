"""Una comisión junto con los nombres de quien la cerró y la reabrió (`US-MF-04a`)."""

from __future__ import annotations

from dataclasses import dataclass

from src.identidad.entities.comision import Comision


@dataclass(frozen=True)
class ComisionConNombres:
    """Lo que la pantalla necesita mostrar de una comisión cerrada o reabierta."""

    comision: Comision
    cerrada_por_nombre: str | None
    reabierta_por_nombre: str | None
