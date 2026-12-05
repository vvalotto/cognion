"""Datos de entrada de la importación, en primitivos, y su paso al dominio (`US-MF-01`).

La lectura del archivo (`frameworks/api`) no conoce entidades (`ADR-031`): entrega estos tipos.
"""

from __future__ import annotations

from dataclasses import dataclass

from src.banco_preguntas.entities.dificultad import Dificultad
from src.banco_preguntas.entities.importacion_preguntas import (
    ErrorDePregunta,
    LecturaDePregunta,
    PreguntaPorImportar,
)
from src.banco_preguntas.entities.importancia import Importancia
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.banco_preguntas.entities.opcion import Opcion


@dataclass(frozen=True)
class DatosLeidos:
    """Los campos de una pregunta sin errores de formato."""

    texto: str
    unidad_tematica: str
    tema: str
    dificultad: Dificultad
    importancia: Importancia
    respuesta_correcta: bool | None = None


@dataclass(frozen=True)
class PreguntaLeida:
    """Un elemento del archivo: sus errores `(campo, problema)`, opciones y datos si se leyeron."""

    posicion: int
    enunciado: str | None
    errores: tuple[tuple[str, str], ...] = ()
    opciones: tuple[tuple[str, bool], ...] | None = None
    datos: DatosLeidos | None = None


@dataclass(frozen=True)
class ArchivoLeido:
    """El archivo leído: rechazado (`motivo` y `mensaje`) o con sus preguntas."""

    preguntas: tuple[PreguntaLeida, ...] = ()
    motivo: str | None = None
    mensaje: str | None = None


def lecturas_de(archivo: ArchivoLeido) -> list[LecturaDePregunta]:
    """Las preguntas del archivo como lecturas del dominio."""
    return [a_lectura(pregunta) for pregunta in archivo.preguntas]


def rechazo_de(archivo: ArchivoLeido) -> tuple[str, str] | None:
    """`(motivo, mensaje)` si el archivo entero se rechazó."""
    if archivo.motivo is None:
        return None
    return archivo.motivo, archivo.mensaje or archivo.motivo


def a_lectura(leida: PreguntaLeida) -> LecturaDePregunta:
    """Arma la lectura del dominio de un elemento del archivo."""
    opciones = (
        None
        if leida.opciones is None
        else tuple(Opcion(texto=texto, es_correcta=correcta) for texto, correcta in leida.opciones)
    )
    errores = tuple(
        ErrorDePregunta(leida.posicion, leida.enunciado, campo, problema)
        for campo, problema in leida.errores
    )
    datos = leida.datos
    pregunta = (
        None
        if datos is None
        else PreguntaPorImportar(
            posicion=leida.posicion,
            metadatos=MetadatosPregunta(
                datos.texto,
                datos.unidad_tematica,
                datos.tema,
                datos.dificultad,
                datos.importancia,
            ),
            opciones=opciones or (),
            respuesta_correcta=datos.respuesta_correcta,
        )
    )
    return LecturaDePregunta(leida.posicion, leida.enunciado, errores, opciones, pregunta)
