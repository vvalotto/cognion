"""Esquemas Pydantic de la API para el estudiante: solo lo suyo y lo cerrado."""

from __future__ import annotations

from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel

from src.trabajos_practicos.frameworks.api.schemas import PesosSchema
from src.trabajos_practicos.frameworks.api.schemas_de_evaluacion import (
    NotaResponse,
    ValorDeCriterio,
)
from src.trabajos_practicos.frameworks.api.schemas_de_final import NotaFinalResponse


class MiTrabajoEnListaResponse(BaseModel):
    """Un trabajo práctico que cursa."""

    id: UUID
    nombre: str
    materia_nombre: str
    horario: str


class IntegranteResponse(BaseModel):
    """Alguien de su grupo."""

    nombre: str
    soy_yo: bool


class MiGrupoResponse(BaseModel):
    """Su grupo de hoy."""

    nombre: str
    integrantes: list[IntegranteResponse]


class MiCriterioResponse(BaseModel):
    """Un criterio de la rúbrica; con nota solo si la entrega está cerrada."""

    texto: str
    nota: NotaResponse | None


class MiEntregaResponse(BaseModel):
    """Una entrega; con nota solo si está cerrada."""

    id: UUID
    nombre: str
    consigna: str
    estado: Literal["sin_nota", "en_revision", "cerrada", "anulada"]
    nota: NotaResponse | None
    criterios: list[MiCriterioResponse]


class MiNotaFinalResponse(BaseModel):
    """Su nota final; sin datos mientras no esté cerrada."""

    estado: Literal["sin_nota", "en_revision", "cerrada"]
    nota: NotaFinalResponse | None
    ausente: bool
    oral: Decimal | None
    material: ValorDeCriterio | None


class MiTrabajoResponse(MiTrabajoEnListaResponse):
    """Un trabajo práctico con sus notas; el promedio es de las entregas cerradas."""

    pesos: PesosSchema
    grupo: MiGrupoResponse | None
    entregas: list[MiEntregaResponse]
    promedio: NotaResponse | None
    entregas_con_nota: int
    entregas_que_cuentan: int
    final: MiNotaFinalResponse
