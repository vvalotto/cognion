"""Schemas Pydantic de request/response de la API del BC Banco de Preguntas."""

from __future__ import annotations

from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StrictBool

from src.banco_preguntas.entities.dificultad import Dificultad
from src.banco_preguntas.entities.importancia import Importancia

MAX_ENUNCIADO = 2000
MAX_OPCION = 500
MAX_ETIQUETA = 200
"""Largos máximos, iguales para la carga manual y la importación (`US-MF-01`)."""

MAX_PREGUNTAS_POR_ARCHIVO = 200


class CrearMateriaRequest(BaseModel):
    """Body de la request de alta de materia."""

    nombre: str = Field(..., min_length=1, max_length=200)


class EditarMateriaRequest(BaseModel):
    """Body de la request de corrección del nombre de una materia existente."""

    nombre: str = Field(..., min_length=1, max_length=200)


class MateriaResponse(BaseModel):
    """Representación de una materia (y su banco) devuelta por la API."""

    id: UUID
    nombre: str
    banco_id: UUID


class MateriaBasicaResponse(BaseModel):
    """Representación de una materia sin su banco (alcanza para edición y baja)."""

    id: UUID
    nombre: str
    activa: bool


class MateriaListItemResponse(BaseModel):
    """Representación de una materia en el listado, con la cantidad de preguntas activas."""

    id: UUID
    nombre: str
    banco_id: UUID
    cantidad_preguntas_activas: int
    activa: bool


class OpcionSchema(BaseModel):
    """Una opción de respuesta en el body de la request."""

    texto: str = Field(..., min_length=1, max_length=MAX_OPCION)
    es_correcta: bool


class CargarPreguntaOpcionMultipleRequest(BaseModel):
    """Body de la request de carga de pregunta de opción múltiple."""

    banco_id: UUID
    texto: str = Field(..., min_length=1, max_length=MAX_ENUNCIADO)
    opciones: list[OpcionSchema]
    unidad_tematica: str = Field(..., min_length=1, max_length=MAX_ETIQUETA)
    tema: str = Field(..., min_length=1, max_length=MAX_ETIQUETA)
    dificultad: Dificultad
    importancia: Importancia


class PreguntaOpcionMultipleResponse(BaseModel):
    """Representación de una pregunta de opción múltiple devuelta por la API."""

    id: UUID
    banco_id: UUID
    texto: str
    opciones: list[OpcionSchema]
    unidad_tematica: str
    tema: str
    dificultad: Dificultad
    importancia: Importancia
    activa: bool


class CargarPreguntaVerdaderoFalsoRequest(BaseModel):
    """Body de la request de carga de pregunta Verdadero/Falso."""

    banco_id: UUID
    texto: str = Field(..., min_length=1, max_length=MAX_ENUNCIADO)
    respuesta_correcta: bool
    unidad_tematica: str = Field(..., min_length=1, max_length=MAX_ETIQUETA)
    tema: str = Field(..., min_length=1, max_length=MAX_ETIQUETA)
    dificultad: Dificultad
    importancia: Importancia


class EditarPreguntaRequest(BaseModel):
    """Body de la request de edición de pregunta.

    `opciones` aplica solo si la pregunta es de opción múltiple; `respuesta_correcta` solo si
    es Verdadero/Falso — el tipo no es editable, se infiere de la pregunta ya persistida.
    """

    texto: str = Field(..., min_length=1, max_length=MAX_ENUNCIADO)
    unidad_tematica: str = Field(..., min_length=1, max_length=MAX_ETIQUETA)
    tema: str = Field(..., min_length=1, max_length=MAX_ETIQUETA)
    dificultad: Dificultad
    importancia: Importancia
    opciones: list[OpcionSchema] | None = None
    respuesta_correcta: bool | None = None


class PreguntaVerdaderoFalsoResponse(BaseModel):
    """Representación de una pregunta Verdadero/Falso devuelta por la API."""

    id: UUID
    banco_id: UUID
    texto: str
    respuesta_correcta: bool
    unidad_tematica: str
    tema: str
    dificultad: Dificultad
    importancia: Importancia
    activa: bool


class PreguntasPaginadasResponse(BaseModel):
    """Página de preguntas junto con el total que matchea los filtros (US-ADJ-03)."""

    preguntas: list[PreguntaOpcionMultipleResponse | PreguntaVerdaderoFalsoResponse]
    total: int


class OpcionImportadaSchema(OpcionSchema):
    """Una opción dentro del archivo de importación: sin campos de más ni conversiones."""

    model_config = ConfigDict(extra="forbid")

    es_correcta: StrictBool


class _PreguntaImportadaSchema(BaseModel):
    """Campos comunes de una pregunta del archivo de importación (`US-MF-01`)."""

    model_config = ConfigDict(extra="forbid")

    texto: str = Field(..., min_length=1, max_length=MAX_ENUNCIADO)
    unidad_tematica: str = Field(..., min_length=1, max_length=MAX_ETIQUETA)
    tema: str = Field(..., min_length=1, max_length=MAX_ETIQUETA)
    dificultad: Dificultad
    importancia: Importancia


class OpcionMultipleImportadaSchema(_PreguntaImportadaSchema):
    """Pregunta de opción múltiple del archivo; las opciones se validan una por una."""

    tipo: Literal["opcion_multiple"]
    opciones: list[Any]


class VerdaderoFalsoImportadaSchema(_PreguntaImportadaSchema):
    """Pregunta de verdadero/falso del archivo."""

    tipo: Literal["verdadero_falso"]
    respuesta_correcta: StrictBool


class ImportacionRequest(BaseModel):
    """Body de la vista previa y de la importación.

    `archivo` es el contenido del JSON tal cual: se valida después, para informar los errores de
    todas las preguntas en lugar de cortar en el primer `422`.
    """

    banco_id: UUID
    archivo: dict[str, Any]


class RechazoResponse(BaseModel):
    """Por qué no se pudo leer el archivo."""

    motivo: str
    mensaje: str


class ErrorImportacionResponse(BaseModel):
    """Un problema de una pregunta del archivo."""

    posicion: int
    enunciado: str | None
    campo: str
    problema: str


class PreguntaPrevisualizadaResponse(BaseModel):
    """Una pregunta que se importaría."""

    posicion: int
    texto: str
    unidad_tematica: str
    tema: str
    dificultad: Dificultad
    importancia: Importancia
    opciones: list[OpcionSchema] | None
    respuesta_correcta: bool | None


class DuplicadaResponse(BaseModel):
    """Una pregunta que se omite."""

    posicion: int
    enunciado: str
    posicion_original: int | None


class ParNuevoResponse(BaseModel):
    """Una unidad y tema que el banco todavía no usa."""

    unidad_tematica: str
    tema: str


class VistaPreviaImportacionResponse(BaseModel):
    """Resultado de la vista previa."""

    rechazo: RechazoResponse | None
    total: int
    errores: list[ErrorImportacionResponse]
    a_importar: list[PreguntaPrevisualizadaResponse]
    duplicadas: list[DuplicadaResponse]
    pares_nuevos: list[ParNuevoResponse]


class ImportacionResponse(BaseModel):
    """Resultado de la importación."""

    agregadas: int
    omitidas: int
    total_activas: int
