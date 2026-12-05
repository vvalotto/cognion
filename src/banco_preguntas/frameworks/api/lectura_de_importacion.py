"""Lectura del archivo de importación: formato, campo por campo (`US-MF-01`, `ADR-036`).

Junta los errores de todas las preguntas y los dice en español. Las reglas de negocio (opciones,
duplicadas) son del dominio; acá solo se valida la forma, con los mismos límites que la carga manual.
"""

from __future__ import annotations

from typing import Any

from pydantic import ValidationError
from pydantic_core import ErrorDetails

from src.banco_preguntas.frameworks.api.schemas import (
    MAX_PREGUNTAS_POR_ARCHIVO,
    OpcionImportadaSchema,
    OpcionMultipleImportadaSchema,
    VerdaderoFalsoImportadaSchema,
)
from src.banco_preguntas.interface_adapters.controllers.lectura_importada import (
    ArchivoLeido,
    DatosLeidos,
    PreguntaLeida,
)

VERSION = 1
_CAMPOS_DE_LA_RAIZ = {"version", "preguntas"}
_ESQUEMAS: dict[str, type[OpcionMultipleImportadaSchema] | type[VerdaderoFalsoImportadaSchema]] = {
    "opcion_multiple": OpcionMultipleImportadaSchema,
    "verdadero_falso": VerdaderoFalsoImportadaSchema,
}
_PROBLEMAS = {
    "missing": "Falta el campo.",
    "extra_forbidden": "Campo desconocido.",
    "string_type": "Tiene que ser un texto.",
    "string_too_short": "No puede estar vacío.",
    "bool_type": "Tiene que ser true o false.",
    "list_type": "Tiene que ser una lista.",
}


def leer_archivo(archivo: dict[str, Any]) -> ArchivoLeido:
    """Lee el contenido del JSON: lo rechaza entero o devuelve cada pregunta con sus errores."""
    rechazo = _rechazo_de(archivo)
    if rechazo is not None:
        motivo, mensaje = rechazo
        return ArchivoLeido(motivo=motivo, mensaje=mensaje)
    return ArchivoLeido(
        preguntas=tuple(
            _leer_pregunta(posicion, elemento)
            for posicion, elemento in enumerate(archivo["preguntas"], start=1)
        )
    )


def _rechazo_de(archivo: dict[str, Any]) -> tuple[str, str] | None:
    """`(motivo, mensaje)` si el archivo entero no cumple el formato."""
    desconocidos = sorted(set(archivo) - _CAMPOS_DE_LA_RAIZ)
    if desconocidos:
        return (
            "campo_desconocido",
            f"El archivo tiene campos desconocidos: {', '.join(desconocidos)}.",
        )
    version = archivo.get("version")
    if type(version) is not int or version != VERSION:
        return "version", f"Falta «version» o no es {VERSION}."
    preguntas = archivo.get("preguntas")
    if not isinstance(preguntas, list) or not preguntas:
        return "sin_preguntas", "El archivo no trae preguntas."
    if len(preguntas) > MAX_PREGUNTAS_POR_ARCHIVO:
        return "demasiadas", (
            f"El archivo tiene {len(preguntas)} preguntas y el máximo es "
            f"{MAX_PREGUNTAS_POR_ARCHIVO}. Dividilo y volvé a subirlo."
        )
    return None


def _leer_pregunta(posicion: int, elemento: Any) -> PreguntaLeida:
    """Lee un elemento de `preguntas`."""
    if not isinstance(elemento, dict):
        return PreguntaLeida(posicion, None, (("pregunta", "Tiene que ser un objeto."),))
    texto = elemento.get("texto")
    enunciado = texto if isinstance(texto, str) else None
    tipo = elemento.get("tipo")
    esquema = _ESQUEMAS.get(tipo) if isinstance(tipo, str) else None
    if esquema is None:
        problema = "Tiene que ser «opcion_multiple» o «verdadero_falso»."
        return PreguntaLeida(posicion, enunciado, (("tipo", problema),))

    errores: list[tuple[str, str]] = []
    opciones = None
    if esquema is OpcionMultipleImportadaSchema:
        opciones, errores = _leer_opciones(elemento.get("opciones"))
    try:
        pregunta = esquema.model_validate(elemento)
    except ValidationError as error:
        errores = [_traducir(detalle) for detalle in error.errors()] + errores
        return PreguntaLeida(posicion, enunciado, tuple(errores), opciones)
    if errores:
        return PreguntaLeida(posicion, enunciado, tuple(errores), opciones)
    return PreguntaLeida(
        posicion,
        enunciado,
        opciones=opciones,
        datos=DatosLeidos(
            texto=pregunta.texto,
            unidad_tematica=pregunta.unidad_tematica,
            tema=pregunta.tema,
            dificultad=pregunta.dificultad,
            importancia=pregunta.importancia,
            respuesta_correcta=getattr(pregunta, "respuesta_correcta", None),
        ),
    )


def _leer_opciones(
    valor: Any,
) -> tuple[tuple[tuple[str, bool], ...] | None, list[tuple[str, str]]]:
    """Las opciones leídas y sus errores. Sin lista o con alguna inválida no hay opciones.

    Que falte la lista o no sea una lista lo informa el esquema de la pregunta.
    """
    if not isinstance(valor, list):
        return None, []
    leidas: list[tuple[str, bool]] = []
    errores: list[tuple[str, str]] = []
    for numero, elemento in enumerate(valor, start=1):
        try:
            opcion = OpcionImportadaSchema.model_validate(elemento)
        except ValidationError as error:
            errores.extend(_traducir(d, f"opciones[{numero}]") for d in error.errors())
        else:
            leidas.append((opcion.texto, opcion.es_correcta))
    return (None if errores else tuple(leidas)), errores


def _traducir(detalle: ErrorDetails, prefijo: str = "") -> tuple[str, str]:
    """`(campo, problema)` en español a partir de un error de Pydantic."""
    ruta = ".".join(str(parte) for parte in detalle["loc"])
    campo = ".".join(parte for parte in (prefijo, ruta) if parte) or "pregunta"
    tipo = detalle["type"]
    if tipo in _PROBLEMAS:
        return campo, _PROBLEMAS[tipo]
    if tipo == "enum":
        return campo, f"«{detalle['input']}» no es válido. Usá alto, medio o bajo."
    if tipo == "string_too_long":
        return campo, f"Supera los {detalle['ctx']['max_length']} caracteres."
    if tipo == "model_type":
        return campo, "Tiene que ser un objeto."
    return campo, "Valor inválido."
