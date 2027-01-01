"""Esquemas Pydantic de la API para evaluar trabajos prácticos."""

from __future__ import annotations

from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from src.trabajos_practicos.frameworks.api.schemas import PersonaResponse

ValorDeCriterio = Literal["insuficiente", "alcanzado", "superado"]
EstadoDelGrupo = Literal[
    "sin_empezar",
    "a_medias",
    "falta_otro_docente",
    "lista_para_cerrar",
    "sin_evaluar",
    "con_confirmaciones",
    "cerrada",
    "reabierta",
]


class NotaResponse(BaseModel):
    """Una nota con dos decimales, como texto («7.75»), y su nivel, que sale de la nota exacta."""

    valor: Decimal
    nivel: ValorDeCriterio


class MarcarCriterioRequest(BaseModel):
    """Con qué se califica el criterio."""

    valor: ValorDeCriterio


class ObservacionRequest(BaseModel):
    """La observación, que reemplaza a la anterior; vacía, la borra."""

    texto: str = Field(max_length=2000)


class DocenteQueEvaluaResponse(BaseModel):
    """Un docente al que le toca el grupo, y si ya confirmó."""

    id: UUID
    nombre: str
    confirmo: bool


class CriterioMarcadoResponse(BaseModel):
    """Un criterio y con qué lo calificó quien consulta; nulo si no lo marcó."""

    id: UUID
    texto: str
    valor: ValorDeCriterio | None


class EvaluacionDeEntregaResponse(BaseModel):
    """La evaluación de quien consulta."""

    grupo_id: UUID
    grupo_nombre: str
    integrantes: list[PersonaResponse]
    entrega_id: UUID
    entrega_nombre: str
    criterios: list[CriterioMarcadoResponse]
    observacion: str
    confirmada: bool
    otros_docentes: list[DocenteQueEvaluaResponse]


class GrupoDelTableroResponse(BaseModel):
    """Un grupo y cómo va para quien consulta; la nota, solo si su entrega está cerrada."""

    id: UUID
    nombre: str
    integrantes: list[PersonaResponse]
    docentes: list[DocenteQueEvaluaResponse]
    me_toca: bool
    estado: EstadoDelGrupo
    confirme: bool
    criterios_marcados: int
    nota: NotaResponse | None


class TableroResponse(BaseModel):
    """Los grupos de la comisión en una entrega."""

    entrega_id: UUID
    grupos: list[GrupoDelTableroResponse]
