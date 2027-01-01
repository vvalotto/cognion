"""Esquemas Pydantic de la API de Trabajos prácticos."""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, Field

Nombre = Annotated[str, Field(max_length=200)]
Texto = Annotated[str, Field(max_length=500)]


class PesosSchema(BaseModel):
    """Los pesos de la nota final, en porcentaje."""

    entregas: int
    oral: int
    material: int


class DefinirTrabajoPracticoRequest(BaseModel):
    """Datos para definir el trabajo práctico de una comisión."""

    comision_id: UUID
    nombre: Nombre


class CambiarTrabajoPracticoRequest(BaseModel):
    """Cambio de nombre, de pesos o de ambos; lo que no viene no cambia."""

    nombre: Nombre | None = None
    pesos: PesosSchema | None = None


class EntregaRequest(BaseModel):
    """Contenido de una entrega."""

    nombre: Nombre
    consigna: str = Field(default="", max_length=2000)
    criterios: list[Texto] = Field(max_length=50)


class ComisionDestinoRequest(BaseModel):
    """Comisión a la que se aplica o se copia el trabajo."""

    comision_id: UUID


class AnularEntregaRequest(BaseModel):
    """Entrega que deja de contar en la comisión."""

    entrega_id: UUID


class EstudiantesRequest(BaseModel):
    """Estudiantes que arman un grupo o se suman a uno."""

    estudiantes_ids: list[UUID] = Field(max_length=200)


class CambioDeGrupoRequest(BaseModel):
    """Un integrante y el grupo al que pasa."""

    estudiante_id: UUID
    grupo_destino_id: UUID


class DocentesRequest(BaseModel):
    """Los docentes que evalúan; reemplazan a los que había."""

    docentes_ids: list[UUID] = Field(max_length=50)


class CriterioResponse(BaseModel):
    """Un criterio de la rúbrica."""

    id: UUID
    texto: str


class EntregaResponse(BaseModel):
    """Una entrega con su rúbrica."""

    id: UUID
    nombre: str
    consigna: str
    criterios: list[CriterioResponse]
    rubrica_fija: bool


class AplicacionResponse(BaseModel):
    """Una comisión donde se usa el trabajo."""

    comision_id: UUID
    horario: str
    abierta: bool
    entregas_anuladas: list[UUID]


class TrabajoPracticoResponse(BaseModel):
    """El trabajo práctico completo."""

    id: UUID
    materia_id: UUID
    materia_nombre: str
    nombre: str
    pesos: PesosSchema
    entregas: list[EntregaResponse]
    aplicaciones: list[AplicacionResponse]


class TrabajoPracticoResumenResponse(BaseModel):
    """Un trabajo práctico del listado."""

    id: UUID
    nombre: str
    cantidad_entregas: int
    comisiones_ids: list[UUID]


class PersonaResponse(BaseModel):
    """Un estudiante o un docente."""

    id: UUID
    nombre: str


class DocentesDeEntregaResponse(BaseModel):
    """Quiénes evalúan una entrega en lugar de los docentes del grupo."""

    entrega_id: UUID
    docentes: list[PersonaResponse]


class GrupoResponse(BaseModel):
    """Un grupo con sus integrantes y quiénes lo evalúan."""

    id: UUID
    nombre: str
    integrantes: list[PersonaResponse]
    docentes: list[PersonaResponse]
    cambios_por_entrega: list[DocentesDeEntregaResponse]


class GruposResponse(BaseModel):
    """Los grupos de una comisión, quiénes no tienen y qué docentes se pueden asignar."""

    grupos: list[GrupoResponse]
    sin_grupo: list[PersonaResponse]
    docentes: list[PersonaResponse]
    evaluacion_empezada: bool
