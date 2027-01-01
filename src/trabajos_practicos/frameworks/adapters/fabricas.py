"""Arma los adaptadores hacia otros contextos sobre una sesión."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from src.banco_preguntas.publico import MateriasDeBanco
from src.identidad.publico import ComisionesDeIdentidad, EstadoDeComisiones
from src.trabajos_practicos.frameworks.adapters.comisiones_port_in_process import (
    ComisionesPortInProcess,
)
from src.trabajos_practicos.frameworks.adapters.materias_port_in_process import (
    MateriasPortInProcess,
)


def crear_adaptador_de_comisiones(session: AsyncSession) -> ComisionesPortInProcess:
    """El adaptador hacia Identidad."""
    return ComisionesPortInProcess(ComisionesDeIdentidad(session), EstadoDeComisiones(session))


def crear_adaptador_de_materias(session: AsyncSession) -> MateriasPortInProcess:
    """El adaptador hacia Banco de Preguntas."""
    return MateriasPortInProcess(MateriasDeBanco(session))
