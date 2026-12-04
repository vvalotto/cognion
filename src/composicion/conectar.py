"""Registro de las tres conexiones entre contextos (`ADR-033`, `US-12.4.3`)."""

from __future__ import annotations

from src.actividad_evaluativa.publico import EvaluacionesDeActividad
from src.banco_preguntas.publico import MateriasDeBanco
from src.composicion.adaptadores import (
    ComisionesDesdeIdentidad,
    EvaluacionesDesdeActividad,
    MateriasDesdeBanco,
)
from src.identidad.frameworks.conexiones import EVALUACIONES, MATERIAS
from src.identidad.publico import ComisionesDeIdentidad
from src.notificaciones.frameworks.conexiones import COMISIONES


def conectar_contextos() -> None:
    """Registra las tres conexiones; se puede llamar más de una vez."""
    MATERIAS.registrar(lambda session: MateriasDesdeBanco(MateriasDeBanco(session)))
    EVALUACIONES.registrar(
        lambda session: EvaluacionesDesdeActividad(EvaluacionesDeActividad(session))
    )
    COMISIONES.registrar(lambda session: ComisionesDesdeIdentidad(ComisionesDeIdentidad(session)))
