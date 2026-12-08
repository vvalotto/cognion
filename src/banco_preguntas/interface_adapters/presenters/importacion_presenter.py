"""Presenter de la importación de preguntas (`US-MF-01`, `ADR-031`)."""

from __future__ import annotations

from dataclasses import dataclass

from src.banco_preguntas.entities.dificultad import Dificultad
from src.banco_preguntas.entities.importacion_preguntas import (
    AnalisisDeImportacion,
    PreguntaPorImportar,
)
from src.banco_preguntas.entities.importancia import Importancia
from src.banco_preguntas.interface_adapters.presenters.banco_presenter import OpcionSalida
from src.banco_preguntas.use_cases.importar_preguntas import ResultadoImportacion


@dataclass(frozen=True)
class RechazoSalida:
    """Por qué no se pudo leer el archivo."""

    motivo: str
    mensaje: str


@dataclass(frozen=True)
class ErrorImportacionSalida:
    """Un problema de una pregunta del archivo."""

    posicion: int
    enunciado: str | None
    campo: str
    problema: str


@dataclass(frozen=True)
class PreguntaPrevisualizadaSalida:
    """Una pregunta que se importaría. Sin `opciones` es de verdadero/falso."""

    posicion: int
    texto: str
    unidad_tematica: str
    tema: str
    dificultad: Dificultad
    importancia: Importancia
    opciones: list[OpcionSalida] | None
    respuesta_correcta: bool | None


@dataclass(frozen=True)
class DuplicadaSalida:
    """Una pregunta que se omite; `posicion_original` es `None` si ya está en el banco."""

    posicion: int
    enunciado: str
    posicion_original: int | None


@dataclass(frozen=True)
class ParNuevoSalida:
    """Una unidad y tema que el banco todavía no usa."""

    unidad_tematica: str
    tema: str


@dataclass(frozen=True)
class VistaPreviaSalida:
    """La vista previa completa."""

    rechazo: RechazoSalida | None
    total: int
    errores: list[ErrorImportacionSalida]
    a_importar: list[PreguntaPrevisualizadaSalida]
    duplicadas: list[DuplicadaSalida]
    pares_nuevos: list[ParNuevoSalida]


@dataclass(frozen=True)
class ImportacionSalida:
    """El resultado de importar."""

    agregadas: int
    omitidas: int
    total_activas: int


def presentar_vista_previa(
    analisis: AnalisisDeImportacion, rechazo: tuple[str, str] | None
) -> VistaPreviaSalida:
    """Arma la salida; `rechazo` es `(motivo, mensaje)` de un archivo que no se pudo leer."""
    return VistaPreviaSalida(
        rechazo=None if rechazo is None else RechazoSalida(*rechazo),
        total=analisis.total,
        errores=[
            ErrorImportacionSalida(e.posicion, e.enunciado, e.campo, e.problema)
            for e in analisis.errores
        ],
        a_importar=[_presentar_pregunta(p) for p in analisis.a_importar],
        duplicadas=[
            DuplicadaSalida(d.posicion, d.enunciado, d.posicion_original)
            for d in analisis.duplicadas
        ],
        pares_nuevos=[ParNuevoSalida(unidad, tema) for unidad, tema in analisis.pares_nuevos],
    )


def presentar_importacion(resultado: ResultadoImportacion) -> ImportacionSalida:
    """Arma la salida de la importación."""
    return ImportacionSalida(resultado.agregadas, resultado.omitidas, resultado.total_activas)


def _presentar_pregunta(pregunta: PreguntaPorImportar) -> PreguntaPrevisualizadaSalida:
    """Arma una pregunta de la vista previa."""
    metadatos = pregunta.metadatos
    opciones = (
        [OpcionSalida(o.texto, o.es_correcta) for o in pregunta.opciones]
        if pregunta.es_opcion_multiple
        else None
    )
    return PreguntaPrevisualizadaSalida(
        posicion=pregunta.posicion,
        texto=metadatos.texto,
        unidad_tematica=metadatos.unidad_tematica,
        tema=metadatos.tema,
        dificultad=metadatos.dificultad,
        importancia=metadatos.importancia,
        opciones=opciones,
        respuesta_correcta=pregunta.respuesta_correcta,
    )
