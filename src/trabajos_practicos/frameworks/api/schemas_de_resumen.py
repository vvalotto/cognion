"""Esquemas Pydantic de la API para el resumen de la comisión."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel

from src.trabajos_practicos.frameworks.api.schemas_de_evaluacion import (
    NotaResponse,
    ValorDeCriterio,
)


class TotalesResponse(BaseModel):
    """Cuánto se lleva cerrado; el promedio es de las entregas cerradas."""

    entregas_cerradas: int
    entregas: int
    promedio: Decimal | None
    finales_cerradas: int
    grupos: int


class EntregaDelResumenResponse(BaseModel):
    """Una entrega del trabajo, en orden."""

    id: UUID
    nombre: str
    anulada: bool


class CasilleroResponse(BaseModel):
    """Un grupo en una entrega; la nota, solo si está cerrada."""

    estado: Literal["sin_cerrar", "en_revision", "cerrada", "anulada"]
    nota: NotaResponse | None


class GrupoDelResumenResponse(BaseModel):
    """Un grupo, con un casillero por entrega en el mismo orden."""

    id: UUID
    nombre: str
    casilleros: list[CasilleroResponse]
    promedio: Decimal | None


class EstudianteDelResumenResponse(BaseModel):
    """De dónde sale la nota final de un estudiante; puede cambiar mientras no esté cerrada."""

    id: UUID
    nombre: str
    grupo_nombre: str
    entregas: Decimal | None
    oral: Decimal | None
    oral_oculto: bool
    ausente: bool
    material: ValorDeCriterio | None
    nota: int | None
    nivel: ValorDeCriterio | None
    cerrada: bool


class ResumenResponse(BaseModel):
    """Todas las notas de la comisión."""

    materia_nombre: str
    horario: str
    trabajo_nombre: str
    emitido_por: str
    emitido_en: datetime
    totales: TotalesResponse
    entregas: list[EntregaDelResumenResponse]
    grupos: list[GrupoDelResumenResponse]
    estudiantes: list[EstudianteDelResumenResponse]


class PendienteResponse(BaseModel):
    """Una entrega, o la nota final, y cuántos grupos tiene sin cerrar."""

    nombre: str
    grupos: int
