"""Cómo se responde cada tipo de pregunta (`US-12.3.3`, `DM-05`).

Todo lo que depende del tipo está aquí: su nombre, la forma que acepta una respuesta, su
corrección, la respuesta correcta, los textos de las opciones y la clave con la que se cuenta en el
histograma. Cada plantilla da acceso a la suya en `regla`; quien la usa no pregunta de qué tipo es
la pregunta.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, ClassVar

from src.banco_preguntas.entities.errors import FormaDeRespuestaInvalida
from src.banco_preguntas.entities.opcion import Opcion

# Muy por encima de cualquier pregunta real y por debajo de lo que no entra en el histograma
# (`RI-07`).
INDICE_DE_OPCION_MAXIMO = 999


@dataclass(frozen=True)
class ReglaVerdaderoFalso:
    """Respuesta `{"valor": bool}`."""

    tipo: ClassVar[str] = "verdadero_falso"
    respuesta_correcta: bool

    def validar(self, contenido: dict[str, Any]) -> None:
        """Levanta `FormaDeRespuestaInvalida` si `contenido` no es `{"valor": bool}`."""
        if contenido.keys() != {"valor"} or not isinstance(contenido["valor"], bool):
            raise FormaDeRespuestaInvalida('La respuesta debe ser {"valor": true | false}.')

    def es_correcta(self, contenido: dict[str, Any]) -> bool:
        """Dice si `contenido`, ya validado, es la respuesta correcta."""
        return bool(contenido["valor"] == self.respuesta_correcta)

    def contenido_correcto(self) -> dict[str, Any]:
        """La respuesta correcta, con la misma forma que una respuesta."""
        return {"valor": self.respuesta_correcta}

    def textos_de_opciones(self) -> list[str] | None:
        """Verdadero/Falso no tiene lista de opciones."""
        return None

    def texto_de_respuesta(self, contenido: dict[str, Any]) -> str:
        """`"Verdadero"` o `"Falso"`, para mostrar la respuesta."""
        return "Verdadero" if contenido.get("valor") is True else "Falso"

    def clave_de_histograma(self, contenido: dict[str, Any]) -> str:
        """`"verdadero"` o `"falso"`."""
        return "verdadero" if contenido["valor"] else "falso"


@dataclass(frozen=True)
class ReglaOpcionMultiple:
    """Respuesta `{"opcion_indice": int}`, la posición de la opción elegida."""

    tipo: ClassVar[str] = "opcion_multiple"
    opciones: tuple[Opcion, ...]

    def validar(self, contenido: dict[str, Any]) -> None:
        """Levanta `FormaDeRespuestaInvalida` si no es un entero de 0 a `INDICE_DE_OPCION_MAXIMO`.

        Un índice mayor que la cantidad de opciones, hasta ese máximo, se acepta (y es
        incorrecto): la pregunta pudo editarse mientras se rendía.
        """
        indice = contenido.get("opcion_indice")
        if (
            contenido.keys() != {"opcion_indice"}
            or not isinstance(indice, int)
            or isinstance(indice, bool)
            or not 0 <= indice <= INDICE_DE_OPCION_MAXIMO
        ):
            raise FormaDeRespuestaInvalida(
                'La respuesta debe ser {"opcion_indice": entero de 0 a '
                f"{INDICE_DE_OPCION_MAXIMO}}}."
            )

    def es_correcta(self, contenido: dict[str, Any]) -> bool:
        """Dice si `contenido`, ya validado, elige la opción correcta."""
        return bool(contenido["opcion_indice"] == self._indice_correcto())

    def contenido_correcto(self) -> dict[str, Any]:
        """La respuesta correcta, con la misma forma que una respuesta."""
        return {"opcion_indice": self._indice_correcto()}

    def textos_de_opciones(self) -> list[str] | None:
        """Textos en el orden original de la pregunta, el de `opcion_indice`."""
        return [opcion.texto for opcion in self.opciones]

    def texto_de_respuesta(self, contenido: dict[str, Any]) -> str:
        """El texto de la opción elegida, o `—` si el índice ya no corresponde a ninguna."""
        indice = contenido.get("opcion_indice")
        if isinstance(indice, int) and 0 <= indice < len(self.opciones):
            return self.opciones[indice].texto
        return "—"

    def clave_de_histograma(self, contenido: dict[str, Any]) -> str:
        """El índice elegido, como texto."""
        return str(contenido["opcion_indice"])

    def _indice_correcto(self) -> int:
        """Posición de la única opción correcta (INV-BP-03)."""
        return next(indice for indice, opcion in enumerate(self.opciones) if opcion.es_correcta)
