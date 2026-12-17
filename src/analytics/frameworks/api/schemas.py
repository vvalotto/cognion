"""Schemas Pydantic de response de la API del BC Analytics (`US-4.1.2`)."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class EvaluacionDetalleResponse(BaseModel):
    """Fila de detalle de una `Evaluacion` finalizada del Estudiante."""

    evaluacion_id: UUID
    actividad_id: UUID
    finalizada_en: datetime
    cantidad_correctas: int
    cantidad_incorrectas: int
    actividad_titulo: str = ""
    actividad_apertura: datetime | None = None


class ResumenDesempenoResponse(BaseModel):
    """Acumulado sobre todas las evaluaciones finalizadas devueltas en el detalle."""

    total_correctas: int
    total_incorrectas: int
    porcentaje_acierto: int
    cantidad_evaluaciones: int


class SesionEnVivoDetalleResponse(BaseModel):
    """Fila de detalle de una sesión en vivo `Finalizada` en la que participó el Estudiante."""

    sesion_id: UUID
    comision_horario: str
    finalizada_en: datetime
    cantidad_preguntas: int
    cantidad_correctas: int
    cantidad_incorrectas: int
    puntaje_final: int
    posicion: int
    total_participantes: int


class DesempenoEstudianteResponse(BaseModel):
    """Respuesta completa de `GET /analytics/materias/{materia_id}/mi-desempeno` (RF-15).

    `sesiones_en_vivo` (`US-ADJ-56`) va separado de `resumen`, que solo cuenta período abierto.
    """

    evaluaciones: list[EvaluacionDetalleResponse]
    resumen: ResumenDesempenoResponse
    sesiones_en_vivo: list[SesionEnVivoDetalleResponse]


class TasaErrorTemaResponse(BaseModel):
    """Fila de `GET /analytics/materias/{materia_id}/tasa-error-por-tema` (RF-17)."""

    unidad_tematica: str
    tema: str
    cantidad_respuestas: int
    cantidad_incorrectas: int
    tasa_error: float


class DesempenoComisionFilaResponse(BaseModel):
    """Fila de `GET /analytics/materias/{id}/comisiones/{id}/desempeno` (`US-ADJ-44`, RF-20)."""

    estudiante_id: UUID
    nombre: str
    porcentaje_aciertos_acumulado: float | None
    actividades_pendientes: int


class EvolucionTemporalPuntoResponse(BaseModel):
    """Punto de la serie individual de `GET .../evolucion-temporal` (`US-ADJ-45`, RF-21)."""

    actividad_id: UUID
    titulo_actividad: str
    finalizada_en: datetime
    porcentaje_acierto: int


class EvolucionTemporalComisionPuntoResponse(BaseModel):
    """Punto de la serie de comisión de `GET .../evolucion-temporal` (`US-ADJ-45`, RF-21)."""

    actividad_id: UUID
    titulo_actividad: str
    porcentaje_aciertos_promedio: float


class RankingPreguntaFalladaResponse(BaseModel):
    """Fila de `GET .../ranking-preguntas-falladas` (`US-ADJ-46`, RF-22)."""

    pregunta_id: UUID
    enunciado: str
    unidad_tematica: str
    tema: str
    cantidad_presentaciones: int
    cantidad_fallos: int
    tasa_error: float


class CompletitudFilaResponse(BaseModel):
    """Fila de detalle de `GET .../completitud`, un estudiante del roster (`US-ADJ-47`, RF-23)."""

    estudiante_id: UUID
    nombre: str
    estado: str


class CompletitudResumenResponse(BaseModel):
    """Conteo agregado por estado de `GET .../completitud` (`US-ADJ-47`, RF-23)."""

    finalizadas: int
    en_curso: int
    suspendidas: int
    sin_iniciar: int


class CompletitudPorActividadResponse(BaseModel):
    """Respuesta completa de `GET /analytics/actividades/{id}/completitud` (`US-ADJ-47`, RF-23)."""

    detalle: list[CompletitudFilaResponse]
    resumen: CompletitudResumenResponse


class FilaDeResultadoResponse(BaseModel):
    """Resultado de un estudiante; `None` = el componente no existe."""

    estudiante_id: UUID
    nombre: str
    evaluaciones: float | None
    en_vivo: float | None
    final: float | None


class ActividadConsideradaResponse(BaseModel):
    """Una actividad que entró en el promedio de evaluaciones."""

    id: UUID
    titulo: str


class SesionConsideradaResponse(BaseModel):
    """Una sesión en vivo que entró en el componente en vivo."""

    id: UUID
    finalizada_en: datetime


class ResultadoDeCierreResponse(BaseModel):
    """Foto del resultado final de una comisión cerrada (`US-MF-04b`)."""

    comision_id: UUID
    materia_nombre: str
    horario: str
    cerrada_en: datetime
    cerrada_por_nombre: str
    politica_id: str
    peso_evaluaciones: float
    no_realizada_cuenta_cero: bool
    calculado_en: datetime
    actividades: list[ActividadConsideradaResponse]
    sesiones: list[SesionConsideradaResponse]
    filas: list[FilaDeResultadoResponse]


class ParametrosDeCalculoRequest(BaseModel):
    """Parámetros que el docente guarda o prueba (`US-MF-04c`)."""

    peso_evaluaciones: float = Field(allow_inf_nan=False)
    no_realizada_cuenta_cero: bool


class ParametrosDeCalculoResponse(BaseModel):
    """Parámetros vigentes de una comisión (`US-MF-04c`)."""

    peso_evaluaciones: float
    no_realizada_cuenta_cero: bool


class VistaPreviaResponse(BaseModel):
    """Resultado provisorio de una comisión abierta (`US-MF-04c`)."""

    filas: list[FilaDeResultadoResponse]
