"""Plantillas de pregunta del banco — un aggregate distinto por tipo concreto."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4

from src.banco_preguntas.entities.dificultad import Dificultad
from src.banco_preguntas.entities.errors import (
    OpcionesInvalidas,
    PreguntaInactiva,
    PreguntaYaEliminada,
    RespuestaCorrectaFaltante,
)
from src.banco_preguntas.entities.importancia import Importancia
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.banco_preguntas.entities.opcion import Opcion
from src.banco_preguntas.entities.regla_de_respuesta import (
    ReglaOpcionMultiple,
    ReglaVerdaderoFalso,
)


def validar_opciones(opciones: list[Opcion]) -> None:
    """Valida INV-BP-02 e INV-BP-03; levanta `OpcionesInvalidas` si no se cumplen."""
    if len(opciones) < 2:
        raise OpcionesInvalidas("Se requieren al menos 2 opciones.")

    correctas = [opcion for opcion in opciones if opcion.es_correcta]
    if len(correctas) != 1:
        raise OpcionesInvalidas("Debe haber exactamente una opción marcada como correcta.")


def _ahora() -> datetime:
    """Timestamp actual en UTC — usado como `fecha_creacion` por defecto."""
    return datetime.now(UTC)


@dataclass
class PreguntaPlantillaVerdaderoFalso:
    """Pregunta de Verdadero/Falso — respuesta correcta fija, sin lista de opciones."""

    id: UUID
    banco_id: UUID
    metadatos: MetadatosPregunta
    respuesta_correcta: bool
    activa: bool = field(default=True)
    fecha_creacion: datetime = field(default_factory=_ahora)

    @property
    def texto(self) -> str:
        """Delegado a `metadatos.texto` — compatibilidad de lectura (`US-ADJ-17`)."""
        return self.metadatos.texto

    @property
    def unidad_tematica(self) -> str:
        """Delegado a `metadatos.unidad_tematica` — compatibilidad de lectura (`US-ADJ-17`)."""
        return self.metadatos.unidad_tematica

    @property
    def tema(self) -> str:
        """Delegado a `metadatos.tema` — compatibilidad de lectura (`US-ADJ-17`)."""
        return self.metadatos.tema

    @property
    def dificultad(self) -> Dificultad:
        """Delegado a `metadatos.dificultad` — compatibilidad de lectura (`US-ADJ-17`)."""
        return self.metadatos.dificultad

    @property
    def importancia(self) -> Importancia:
        """Delegado a `metadatos.importancia` — compatibilidad de lectura (`US-ADJ-17`)."""
        return self.metadatos.importancia

    @property
    def dificultad_valor(self) -> str:
        """Delegado a `metadatos.dificultad_valor` — profundidad 1 en la gateway (`US-ADJ-18`)."""
        return self.metadatos.dificultad_valor

    @property
    def importancia_valor(self) -> str:
        """Delegado a `metadatos.importancia_valor` — profundidad 1 en la gateway (`US-ADJ-18`)."""
        return self.metadatos.importancia_valor

    @property
    def regla(self) -> ReglaVerdaderoFalso:
        """Cómo se responde esta pregunta (`US-12.3.3`)."""
        return ReglaVerdaderoFalso(self.respuesta_correcta)

    @staticmethod
    def crear(
        banco_id: UUID,
        metadatos: MetadatosPregunta,
        respuesta_correcta: bool,
    ) -> PreguntaPlantillaVerdaderoFalso:
        """Crea la pregunta — sin invariantes de negocio adicionales sobre `respuesta_correcta`."""
        return PreguntaPlantillaVerdaderoFalso(
            id=uuid4(),
            banco_id=banco_id,
            metadatos=metadatos,
            respuesta_correcta=respuesta_correcta,
        )

    def nueva_version(
        self, metadatos: MetadatosPregunta, respuesta_correcta: bool | None
    ) -> PreguntaPlantillaVerdaderoFalso:
        """Edita la pregunta sin tocarla: devuelve su versión siguiente; no modifica la actual.

        La nueva es del mismo banco, con otro id y la `fecha_creacion` de esta (mismo lugar en el
        listado); la actual conserva su contenido y el caso de uso la da de baja, para que lo ya
        respondido se siga leyendo como el estudiante lo vio (`US-RT-01`). Si nada cambia, devuelve
        `self` sin modificarla. Levanta `PreguntaInactiva` si `activa = false` y
        `RespuestaCorrectaFaltante` si no se dice cuál es la respuesta: `False` es una respuesta,
        `None` no (`US-RT-07`).
        """
        if not self.activa:
            raise PreguntaInactiva(self.id)
        if respuesta_correcta is None:
            raise RespuestaCorrectaFaltante()
        if metadatos == self.metadatos and respuesta_correcta == self.respuesta_correcta:
            return self

        return PreguntaPlantillaVerdaderoFalso(
            id=uuid4(),
            banco_id=self.banco_id,
            metadatos=metadatos,
            respuesta_correcta=respuesta_correcta,
            fecha_creacion=self.fecha_creacion,
        )

    def eliminar(self) -> None:
        """Da de baja lógica la pregunta (INV-BP-04) — `activa` pasa a `False`.

        Levanta `PreguntaYaEliminada` si `activa` ya era `False`.
        """
        if not self.activa:
            raise PreguntaYaEliminada(self.id)

        self.activa = False


@dataclass
class PreguntaPlantillaOpcionMultiple:
    """Pregunta de opción múltiple — mínimo 2 opciones, exactamente una correcta."""

    id: UUID
    banco_id: UUID
    metadatos: MetadatosPregunta
    opciones: list[Opcion]
    activa: bool = field(default=True)
    fecha_creacion: datetime = field(default_factory=_ahora)

    @property
    def texto(self) -> str:
        """Delegado a `metadatos.texto` — compatibilidad de lectura (`US-ADJ-17`)."""
        return self.metadatos.texto

    @property
    def unidad_tematica(self) -> str:
        """Delegado a `metadatos.unidad_tematica` — compatibilidad de lectura (`US-ADJ-17`)."""
        return self.metadatos.unidad_tematica

    @property
    def tema(self) -> str:
        """Delegado a `metadatos.tema` — compatibilidad de lectura (`US-ADJ-17`)."""
        return self.metadatos.tema

    @property
    def dificultad(self) -> Dificultad:
        """Delegado a `metadatos.dificultad` — compatibilidad de lectura (`US-ADJ-17`)."""
        return self.metadatos.dificultad

    @property
    def importancia(self) -> Importancia:
        """Delegado a `metadatos.importancia` — compatibilidad de lectura (`US-ADJ-17`)."""
        return self.metadatos.importancia

    @property
    def dificultad_valor(self) -> str:
        """Delegado a `metadatos.dificultad_valor` — profundidad 1 en la gateway (`US-ADJ-18`)."""
        return self.metadatos.dificultad_valor

    @property
    def importancia_valor(self) -> str:
        """Delegado a `metadatos.importancia_valor` — profundidad 1 en la gateway (`US-ADJ-18`)."""
        return self.metadatos.importancia_valor

    @property
    def regla(self) -> ReglaOpcionMultiple:
        """Cómo se responde esta pregunta (`US-12.3.3`)."""
        return ReglaOpcionMultiple(tuple(self.opciones))

    @staticmethod
    def crear(
        banco_id: UUID,
        metadatos: MetadatosPregunta,
        opciones: list[Opcion],
    ) -> PreguntaPlantillaOpcionMultiple:
        """Crea la pregunta validando INV-BP-02/03; levanta `OpcionesInvalidas` si no se cumplen."""
        validar_opciones(opciones)

        return PreguntaPlantillaOpcionMultiple(
            id=uuid4(),
            banco_id=banco_id,
            metadatos=metadatos,
            opciones=opciones,
        )

    def nueva_version(
        self, metadatos: MetadatosPregunta, opciones: list[Opcion]
    ) -> PreguntaPlantillaOpcionMultiple:
        """Edita la pregunta sin tocarla: devuelve su versión siguiente; no modifica la actual.

        La nueva es del mismo banco, con otro id y la `fecha_creacion` de esta (mismo lugar en el
        listado); la actual conserva su contenido y el caso de uso la da de baja, para que lo ya
        respondido se siga leyendo como el estudiante lo vio (`US-RT-01`). Si nada cambia, devuelve
        `self` sin modificarla. Levanta `PreguntaInactiva` si `activa = false` y `OpcionesInvalidas`
        si las opciones violan INV-BP-02/03.
        """
        if not self.activa:
            raise PreguntaInactiva(self.id)

        validar_opciones(opciones)
        if metadatos == self.metadatos and opciones == self.opciones:
            return self

        return PreguntaPlantillaOpcionMultiple(
            id=uuid4(),
            banco_id=self.banco_id,
            metadatos=metadatos,
            opciones=opciones,
            fecha_creacion=self.fecha_creacion,
        )

    def eliminar(self) -> None:
        """Da de baja lógica la pregunta (INV-BP-04) — `activa` pasa a `False`.

        Levanta `PreguntaYaEliminada` si `activa` ya era `False`.
        """
        if not self.activa:
            raise PreguntaYaEliminada(self.id)

        self.activa = False
