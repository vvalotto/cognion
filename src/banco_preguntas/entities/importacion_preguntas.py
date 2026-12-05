"""Análisis de un archivo de preguntas a importar (`US-MF-01`, `ADR-036`).

Recibe las preguntas ya leídas (con sus errores de formato) y las preguntas activas del banco, y
decide qué se importaría: aplica las reglas del dominio, detecta duplicadas y calcula los pares
unidad › tema nuevos. No accede a la base ni escribe.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from uuid import UUID

from src.banco_preguntas.entities.errors import OpcionesInvalidas
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.banco_preguntas.entities.opcion import Opcion
from src.banco_preguntas.entities.pregunta_plantilla import (
    PreguntaPlantillaOpcionMultiple,
    PreguntaPlantillaVerdaderoFalso,
    validar_opciones,
)

PreguntaPlantilla = PreguntaPlantillaOpcionMultiple | PreguntaPlantillaVerdaderoFalso

Clave = tuple[str, tuple[str, ...]]
"""Lo que hace a dos preguntas «la misma»: enunciado y opciones normalizados."""


@dataclass(frozen=True)
class ErrorDePregunta:
    """Un problema de una pregunta del archivo, identificada por su posición (desde 1)."""

    posicion: int
    enunciado: str | None
    campo: str
    problema: str


@dataclass(frozen=True)
class PreguntaPorImportar:
    """Una pregunta del archivo con todos sus campos. Sin `opciones` es de verdadero/falso."""

    posicion: int
    metadatos: MetadatosPregunta
    opciones: tuple[Opcion, ...] = ()
    respuesta_correcta: bool | None = None

    @property
    def es_opcion_multiple(self) -> bool:
        """Indica el tipo: de verdadero/falso es la que trae `respuesta_correcta`."""
        return self.respuesta_correcta is None

    def crear_plantilla(self, banco_id: UUID) -> PreguntaPlantilla:
        """Crea la pregunta del banco con las mismas reglas que la carga manual."""
        if self.respuesta_correcta is None:
            return PreguntaPlantillaOpcionMultiple.crear(
                banco_id, self.metadatos, list(self.opciones)
            )
        return PreguntaPlantillaVerdaderoFalso.crear(
            banco_id, self.metadatos, self.respuesta_correcta
        )


@dataclass(frozen=True)
class LecturaDePregunta:
    """Lo que se pudo leer de un elemento del archivo.

    `opciones` viene aunque la pregunta tenga otros errores, para informar la regla de opciones
    junto con ellos. `pregunta` es `None` si hay errores de formato.
    """

    posicion: int
    enunciado: str | None
    errores: tuple[ErrorDePregunta, ...] = ()
    opciones: tuple[Opcion, ...] | None = None
    pregunta: PreguntaPorImportar | None = None


@dataclass(frozen=True)
class Duplicada:
    """Una pregunta que se omite. `posicion_original` es `None` si ya estaba en el banco."""

    posicion: int
    enunciado: str
    posicion_original: int | None


@dataclass(frozen=True)
class AnalisisDeImportacion:
    """Resultado del análisis. Con errores no hay nada para importar."""

    total: int
    activas_en_banco: int
    errores: tuple[ErrorDePregunta, ...] = ()
    a_importar: tuple[PreguntaPorImportar, ...] = ()
    duplicadas: tuple[Duplicada, ...] = ()
    pares_nuevos: tuple[tuple[str, str], ...] = ()


def analizar_importacion(
    lecturas: Sequence[LecturaDePregunta], activas: Sequence[PreguntaPlantilla]
) -> AnalisisDeImportacion:
    """Analiza el archivo contra las preguntas activas del banco."""
    errores = tuple(error for lectura in lecturas for error in _errores_de(lectura))
    if errores:
        return AnalisisDeImportacion(len(lecturas), len(activas), errores=errores)

    a_importar, duplicadas = _separar_duplicadas(
        [lectura.pregunta for lectura in lecturas if lectura.pregunta is not None], activas
    )
    return AnalisisDeImportacion(
        len(lecturas),
        len(activas),
        a_importar=a_importar,
        duplicadas=duplicadas,
        pares_nuevos=_pares_nuevos(a_importar, activas),
    )


def _errores_de(lectura: LecturaDePregunta) -> list[ErrorDePregunta]:
    """Errores de formato de la lectura más el de la regla de opciones, si corresponde."""
    errores = list(lectura.errores)
    if lectura.opciones is not None:
        try:
            validar_opciones(list(lectura.opciones))
        except OpcionesInvalidas as error:
            errores.append(
                ErrorDePregunta(lectura.posicion, lectura.enunciado, "opciones", str(error))
            )
    return errores


def _normalizar(texto: str) -> str:
    """Sin distinguir mayúsculas ni espacios de más; tildes y puntuación sí cuentan."""
    return " ".join(texto.split()).casefold()


def _clave(texto: str, opciones: Sequence[Opcion]) -> Clave:
    """Una de verdadero/falso no tiene opciones, así que nunca coincide con una de opción múltiple."""
    return _normalizar(texto), tuple(sorted(_normalizar(opcion.texto) for opcion in opciones))


def _clave_de_plantilla(plantilla: PreguntaPlantilla) -> Clave:
    """Clave de una pregunta que ya está en el banco."""
    if isinstance(plantilla, PreguntaPlantillaOpcionMultiple):
        return _clave(plantilla.texto, plantilla.opciones)
    return _clave(plantilla.texto, ())


def _separar_duplicadas(
    preguntas: Sequence[PreguntaPorImportar], activas: Sequence[PreguntaPlantilla]
) -> tuple[tuple[PreguntaPorImportar, ...], tuple[Duplicada, ...]]:
    """Separa las nuevas de las repetidas contra el banco o contra una anterior del archivo."""
    en_banco = {_clave_de_plantilla(plantilla) for plantilla in activas}
    vistas: dict[Clave, int] = {}
    nuevas: list[PreguntaPorImportar] = []
    duplicadas: list[Duplicada] = []
    for pregunta in preguntas:
        texto = pregunta.metadatos.texto
        clave = _clave(texto, pregunta.opciones)
        if clave in en_banco:
            duplicadas.append(Duplicada(pregunta.posicion, texto, None))
        elif clave in vistas:
            duplicadas.append(Duplicada(pregunta.posicion, texto, vistas[clave]))
        else:
            vistas[clave] = pregunta.posicion
            nuevas.append(pregunta)
    return tuple(nuevas), tuple(duplicadas)


def _pares_nuevos(
    preguntas: Sequence[PreguntaPorImportar], activas: Sequence[PreguntaPlantilla]
) -> tuple[tuple[str, str], ...]:
    """Pares unidad › tema (comparación exacta) que ninguna pregunta activa usa, sin repetir."""
    usados = {(plantilla.unidad_tematica, plantilla.tema) for plantilla in activas}
    pares = (
        (pregunta.metadatos.unidad_tematica, pregunta.metadatos.tema) for pregunta in preguntas
    )
    return tuple(dict.fromkeys(par for par in pares if par not in usados))
