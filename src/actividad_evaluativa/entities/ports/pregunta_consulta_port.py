"""Puerto de consulta de preguntas activas, dueño de BC Banco de Preguntas.

Comunicación entre BCs solo por puertos definidos en `entities/ports/` (CLAUDE.md) — este
puerto evita que Actividad Evaluativa importe directamente ningún módulo de
`src/banco_preguntas/`.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any
from uuid import UUID

from src.actividad_evaluativa.entities.puntaje_en_vivo import NivelesDePregunta


@dataclass(frozen=True)
class ContenidoPregunta:
    """Texto, opciones y tipo de una `PreguntaPlantilla`, sin exponer la respuesta correcta.

    `opciones` es `None` si el tipo no tiene lista de opciones (Verdadero/Falso) y, si la tiene,
    los textos en el orden original de la pregunta — sin marcar cuál es correcta (INV-AE hot spot
    "sin feedback de corrección", `US-3.4.6`). `tipo` lo dice Banco de Preguntas (`US-12.3.3`).
    """

    texto: str
    opciones: list[str] | None
    tipo: str


@dataclass(frozen=True)
class Correccion:
    """Resultado de corregir una respuesta: acierto y clave con la que cuenta en el histograma."""

    es_correcta: bool
    clave_de_histograma: str


@dataclass(frozen=True)
class DetalleCorreccionPregunta:
    """Texto y respuesta correcta de una `PreguntaPlantilla` — insumo de la revisión.

    `contenido_correcto` tiene el mismo shape que `Respuesta.contenido` (`Evaluacion`), para
    que el llamador pueda comparar/mostrar ambos de forma uniforme sin conocer el tipo
    concreto de la pregunta (`US-3.2.3`, RF-13). `opciones` sigue el mismo criterio que
    `ContenidoPregunta.opciones` — `None` para Verdadero/Falso, lista de textos en el orden
    original para Opción Múltiple — para que el llamador pueda resolver el texto de
    `contenido_propio`/`contenido_correcto` (`{opcion_indice: N}`) sin conocer el tipo
    concreto de la pregunta (`US-3.4.7`).
    """

    texto: str
    contenido_correcto: dict[str, Any]
    opciones: list[str] | None
    como_texto: Callable[[dict[str, Any]], str] | None = None


class PreguntaConsultaPort(ABC):
    """Operaciones de consulta requeridas sobre `PreguntaPlantilla` de BC Banco de Preguntas."""

    @abstractmethod
    async def contar_activas_por_materia(
        self, materia_id: UUID, unidad: str | None = None, tema: str | None = None
    ) -> int:
        """Cuenta las `PreguntaPlantilla` activas del banco de la materia (INV-AE-01).

        `unidad`/`tema` son opcionales y combinables (AND) — si se proveen, cuenta solo las
        que coinciden con ambos (el Docente puede restringir de qué unidad/tema salen las
        preguntas de una Actividad).
        """

    @abstractmethod
    async def listar_ids_activas_por_materia(
        self, materia_id: UUID, unidad: str | None = None, tema: str | None = None
    ) -> list[UUID]:
        """Lista los ids de las `PreguntaPlantilla` activas del banco de la materia.

        Base del sampleo aleatorio (RF-12) — el Use Case hace `random.sample` sobre esta lista,
        el puerto no sabe nada de muestreo. `unidad`/`tema` son opcionales y combinables,
        mismo criterio que `contar_activas_por_materia`.
        """

    @abstractmethod
    async def corregir(self, pregunta_id: UUID, contenido: dict[str, Any]) -> Correccion:
        """Valida la forma de `contenido` y lo corrige contra `pregunta_id` (INV-AE-10).

        Levanta `RespuestaConFormaInvalida` si la forma no es la del tipo de la pregunta.

        Compara contra el estado vigente de la `PreguntaPlantilla` en el momento de la
        llamada — el resultado se persiste de inmediato y queda inmutable a ediciones
        posteriores de esa pregunta en el banco.
        """

    @abstractmethod
    async def obtener_detalle_correccion(self, pregunta_id: UUID) -> DetalleCorreccionPregunta:
        """Devuelve el texto y la respuesta correcta vigente de `pregunta_id` (RF-13).

        Usado por `ObtenerRevisionEvaluacion` (`US-3.2.3`) — a diferencia de
        `corregir`, que solo informa `bool`, la revisión necesita mostrarle al
        estudiante cuál era la respuesta correcta cuando falló o no respondió. `opciones`
        permite además resolver el texto de la respuesta propia del estudiante (`US-3.4.7`).
        """

    @abstractmethod
    async def obtener_contenido(self, pregunta_id: UUID) -> ContenidoPregunta:
        """Devuelve el texto y las opciones vigentes de `pregunta_id`, sin la respuesta correcta.

        Usado por `#est-rendir` (`US-3.4.6`) para renderizar la pregunta actual — a diferencia
        de `obtener_detalle_correccion`, que sí expone qué opción es correcta y no debe
        reusarse antes de que el estudiante finalice la evaluación.
        """

    @abstractmethod
    async def obtener_niveles(self, pregunta_id: UUID) -> NivelesDePregunta:
        """Devuelve la dificultad y la importancia vigentes de `pregunta_id`.

        Insumo del puntaje de la sesión en vivo (`US-6.2.4`, RF-10). El adapter es el único
        lugar que conoce los enums de Banco de Preguntas — el puerto expone solo el vocabulario
        propio de Actividad Evaluativa (`NivelPregunta`).
        """
