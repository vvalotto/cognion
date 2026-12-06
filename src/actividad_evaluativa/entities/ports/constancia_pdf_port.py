"""Puerto que dibuja la constancia de una evaluación como PDF (`US-MF-03`, `ADR-037`)."""

from __future__ import annotations

from abc import ABC, abstractmethod

from src.actividad_evaluativa.entities.constancia import ConstanciaEvaluacion


class ConstanciaPdfPort(ABC):
    """Convierte una `ConstanciaEvaluacion` ya armada en el contenido de un PDF."""

    @abstractmethod
    async def generar(self, constancia: ConstanciaEvaluacion) -> bytes:
        """Devuelve los bytes del PDF. No toca la base ni decide el contenido."""
