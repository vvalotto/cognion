"""Si una actividad sigue existiendo: una eliminada no se puede reconstruir (`US-MF-02`).

Lo usan los dos agregados al reconstruirse, y quienes recorren muchos streams a la vez para
descartar las eliminadas antes de llegar ahí.
"""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.entities.errors import ActividadNoExiste, SesionNoExiste
from src.actividad_evaluativa.entities.eventos import ActividadEvaluativaEliminada
from src.actividad_evaluativa.entities.eventos_base import EventoDeDominio
from src.actividad_evaluativa.entities.eventos_en_vivo import SesionEnVivoEliminada


def fue_eliminada(eventos: list[EventoDeDominio]) -> bool:
    """Si el stream de una actividad o de una sesión tiene su eliminación."""
    return any(
        isinstance(evento, ActividadEvaluativaEliminada | SesionEnVivoEliminada)
        for evento in eventos
    )


def rechazar_actividad_eliminada(eventos: list[EventoDeDominio], actividad_id: UUID) -> None:
    """Levanta `ActividadNoExiste` si la actividad fue eliminada."""
    if fue_eliminada(eventos):
        raise ActividadNoExiste(actividad_id)


def rechazar_sesion_eliminada(eventos: list[EventoDeDominio], sesion_id: UUID) -> None:
    """Levanta `SesionNoExiste` si la sesión fue eliminada."""
    if fue_eliminada(eventos):
        raise SesionNoExiste(sesion_id)
