"""Registro de las conexiones entre contextos (`ADR-033`, `US-12.4.3`)."""

from __future__ import annotations

from src.actividad_evaluativa.publico import EvaluacionesDeActividad, UsoDePreguntas
from src.banco_preguntas.frameworks.conexiones import USO_DE_PREGUNTAS
from src.banco_preguntas.publico import MateriasDeBanco
from src.composicion.adaptadores import (
    ComisionesDesdeIdentidad,
    CuentaActivaDesdeIdentidad,
    EvaluacionesDesdeActividad,
    MateriasDesdeBanco,
    UsoDePreguntasDesdeActividad,
)
from src.identidad.frameworks.conexiones import EVALUACIONES, MATERIAS
from src.identidad.publico import ComisionesDeIdentidad, CuentasDeIdentidad
from src.notificaciones.frameworks.conexiones import COMISIONES
from src.shared.frameworks.cuenta_activa import CUENTA_ACTIVA


def conectar_contextos() -> None:
    """Registra las conexiones; se puede llamar más de una vez."""
    MATERIAS.registrar(lambda session: MateriasDesdeBanco(MateriasDeBanco(session)))
    EVALUACIONES.registrar(
        lambda session: EvaluacionesDesdeActividad(EvaluacionesDeActividad(session))
    )
    COMISIONES.registrar(lambda session: ComisionesDesdeIdentidad(ComisionesDeIdentidad(session)))
    USO_DE_PREGUNTAS.registrar(
        lambda session: UsoDePreguntasDesdeActividad(UsoDePreguntas(session))
    )
    CUENTA_ACTIVA.registrar(lambda session: CuentaActivaDesdeIdentidad(CuentasDeIdentidad(session)))
