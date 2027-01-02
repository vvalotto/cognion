"""Esquemas Pydantic de la API para la entrega final y la nota final."""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field, StrictInt

from src.trabajos_practicos.frameworks.api.schemas import PersonaResponse
from src.trabajos_practicos.frameworks.api.schemas_de_evaluacion import ValorDeCriterio

EstadoDeLaFinal = Literal["con_pendientes", "lista_para_cerrar", "cerrada", "reabierta"]
HechoDeLaFinal = Literal[
    "material_evaluado",
    "oral_puesto",
    "ausencia_marcada",
    "ausencia_quitada",
    "estudiante_recibido",
    "nota_guardada",
    "final_cerrada",
    "final_reabierta",
]


class MaterialRequest(BaseModel):
    """Con qué se califica el material del grupo."""

    valor: ValorDeCriterio


class OralRequest(BaseModel):
    """La nota del oral."""

    nota: StrictInt = Field(ge=1, le=10)


class CerrarFinalRequest(BaseModel):
    """Las notas finales que se vieron en la pantalla, por estudiante."""

    notas: dict[UUID, StrictInt]


class CalculoFinalResponse(BaseModel):
    """Cuánto aporta cada parte y el total sin redondear a entero, como texto («7.85»)."""

    entregas: Decimal
    oral: Decimal
    material: Decimal
    total: Decimal


class NotaFinalResponse(BaseModel):
    """La nota final; sin cálculo si faltó al oral."""

    valor: int
    nivel: ValorDeCriterio
    calculo: CalculoFinalResponse | None


class OralDeDocenteResponse(BaseModel):
    """Un docente que puso su nota; nula si quien consulta todavía no la puede ver."""

    docente_id: UUID
    nombre: str
    nota: int | None


class FinalDeEstudianteResponse(BaseModel):
    """Un integrante: su oral, qué le falta y, si ya se puede ver, su nota."""

    id: UUID
    nombre: str
    ausente: bool
    mi_oral: int | None
    otros_orales: list[OralDeDocenteResponse]
    falta: list[str]
    nota: NotaFinalResponse | None
    nota_oculta: bool


class CambioFinalResponse(BaseModel):
    """Un renglón del historial: qué pasó, quién y cuándo."""

    hecho: HechoDeLaFinal
    docente: str
    en: datetime
    estudiante: str | None
    anterior: str
    nuevo: str


class FinalResponse(BaseModel):
    """La evaluación final de un grupo."""

    grupo_id: UUID
    grupo_nombre: str
    estado: EstadoDeLaFinal
    me_toca: bool
    material: ValorDeCriterio | None
    cerrada_por: str | None
    estudiantes: list[FinalDeEstudianteResponse]
    historial: list[CambioFinalResponse]


class GrupoDelTableroFinalResponse(BaseModel):
    """Cómo va la nota final de un grupo."""

    id: UUID
    nombre: str
    integrantes: list[PersonaResponse]
    me_toca: bool
    estado: EstadoDeLaFinal
    pendientes: int
