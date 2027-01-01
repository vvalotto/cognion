"""Esquemas Pydantic de la API para revisar, cerrar y reabrir la entrega de un grupo."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from src.trabajos_practicos.frameworks.api.schemas import PersonaResponse
from src.trabajos_practicos.frameworks.api.schemas_de_evaluacion import (
    DocenteQueEvaluaResponse,
    NotaResponse,
    ValorDeCriterio,
)

EstadoDeLaEntrega = Literal["en_curso", "cerrada", "reabierta"]
HechoDelHistorial = Literal[
    "evaluacion_confirmada",
    "criterio_corregido",
    "observacion_corregida",
    "entrega_cerrada",
    "entrega_reabierta",
]


class CerrarEntregaRequest(BaseModel):
    """La nota que se vio en la pantalla, como la dio la API."""

    nota: str = Field(pattern=r"^\d{1,2}\.\d{2}$")


class ValorDeDocenteResponse(BaseModel):
    """Con qué calificó un docente un criterio."""

    docente_id: UUID
    valor: ValorDeCriterio


class CriterioRevisadoResponse(BaseModel):
    """Un criterio, su nota y lo que puso cada docente que cuenta."""

    id: UUID
    texto: str
    nota: NotaResponse
    valores: list[ValorDeDocenteResponse]


class NotaDeDocenteResponse(BaseModel):
    """La nota de un docente que cuenta, con su observación."""

    docente_id: UUID
    nombre: str
    nota: NotaResponse
    observacion: str


class CambioDeEvaluacionResponse(BaseModel):
    """Un renglón del historial: qué pasó, quién, cuándo y qué nota quedó."""

    hecho: HechoDelHistorial
    docente: str
    en: datetime
    criterio: str | None
    anterior: str
    nuevo: str
    nota: Decimal | None


class NotasDeEntregaResponse(BaseModel):
    """La nota del grupo, de dónde sale y su historial, del más viejo al más nuevo."""

    nota: NotaResponse
    criterios: list[CriterioRevisadoResponse]
    docentes: list[NotaDeDocenteResponse]
    historial: list[CambioDeEvaluacionResponse]


class RevisionResponse(BaseModel):
    """La entrega de un grupo; `notas` es nulo si quien consulta todavía no las puede ver."""

    grupo_id: UUID
    grupo_nombre: str
    integrantes: list[PersonaResponse]
    entrega_id: UUID
    entrega_nombre: str
    estado: EstadoDeLaEntrega
    me_toca: bool
    docentes: list[DocenteQueEvaluaResponse]
    cerrada_por: str | None
    notas: NotasDeEntregaResponse | None
