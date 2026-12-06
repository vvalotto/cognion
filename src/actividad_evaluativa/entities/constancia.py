"""Constancia de una evaluación finalizada, lista para imprimir (`US-MF-03`, `RF-13`).

El documento se arma aquí como un valor con todo el texto ya resuelto: quien lo dibuja (el puerto
`ConstanciaPdfPort`) no decide nada, solo lo pone en la página. Las horas van en hora de Argentina
(UTC-3, sin horario de verano) con un desplazamiento fijo, para no depender de la base de zonas
horarias del sistema (`ADR-037`).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta, timezone
from uuid import UUID

from src.actividad_evaluativa.entities.revision_evaluacion import (
    DetallePreguntaRevision,
    RevisionEvaluacion,
)

HUSO_ARGENTINA = timezone(timedelta(hours=-3))
SIN_DATO = "—"
SIN_RESPONDER = "Sin responder"


@dataclass(frozen=True)
class PreguntaDeConstancia:
    """Una pregunta del documento: enunciado, respuesta y, solo si falló, la respuesta correcta."""

    numero: int
    enunciado: str
    respuesta: str
    es_correcta: bool
    respuesta_correcta: str | None


@dataclass(frozen=True)
class ConstanciaEvaluacion:
    """Todo lo que lleva la constancia, con el texto ya resuelto."""

    evaluacion_id: UUID
    estudiante: str
    email: str
    materia: str
    comision: str
    actividad: str
    finalizada: str
    generada: str
    cantidad_correctas: int
    cantidad_preguntas: int
    preguntas: list[PreguntaDeConstancia]


@dataclass(frozen=True)
class ConstanciaGenerada:
    """El PDF ya generado y el nombre con el que se descarga."""

    contenido: bytes
    nombre_archivo: str


def hora_argentina(instante: datetime | None) -> str:
    """Formatea un instante como `dd/mm/aaaa hh:mm` en hora de Argentina; `—` si no hay."""
    if instante is None:
        return SIN_DATO
    if instante.tzinfo is None:
        instante = instante.replace(tzinfo=UTC)
    return instante.astimezone(HUSO_ARGENTINA).strftime("%d/%m/%Y %H:%M")


def _pregunta(fila: DetallePreguntaRevision, numero: int) -> PreguntaDeConstancia:
    """Convierte una fila de la revisión; la respuesta correcta ya viene solo si falló."""
    correcta = None if fila.contenido_correcto is None else fila.texto_correcto or SIN_DATO
    respuesta = fila.texto_propio or (SIN_DATO if fila.respondida else SIN_RESPONDER)
    return PreguntaDeConstancia(
        numero=numero,
        enunciado=fila.texto,
        respuesta=respuesta,
        es_correcta=fila.es_correcta,
        respuesta_correcta=correcta,
    )


@dataclass(frozen=True)
class EncabezadoDeConstancia:
    """Los datos que rodean a la evaluación: quién la rindió, de qué materia y comisión, y de qué actividad."""

    estudiante: str
    email: str
    materia: str
    comision: str
    actividad: str


def armar_constancia(
    revision: RevisionEvaluacion, encabezado: EncabezadoDeConstancia, generada_en: datetime
) -> ConstanciaEvaluacion:
    """Arma la constancia a partir de la revisión, su encabezado y el instante de generación."""
    filas = sorted(revision.detalle, key=lambda fila: fila.orden)
    return ConstanciaEvaluacion(
        evaluacion_id=revision.evaluacion_id,
        estudiante=encabezado.estudiante,
        email=encabezado.email,
        materia=encabezado.materia,
        comision=encabezado.comision,
        actividad=encabezado.actividad,
        finalizada=hora_argentina(revision.finalizada_en),
        generada=hora_argentina(generada_en),
        cantidad_correctas=revision.cantidad_correctas,
        cantidad_preguntas=revision.cantidad_preguntas,
        preguntas=[_pregunta(fila, numero) for numero, fila in enumerate(filas, start=1)],
    )
