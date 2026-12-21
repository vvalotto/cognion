"""Puerto de consulta (CQRS, solo lectura) del desempeño de un estudiante en evaluaciones.

Analytics no crea su propio event store (`BC-analytics-modelo.md` §2) — este puerto es la
única forma en que el resto del BC lee el event store ajeno de Actividad Evaluativa, sin
conocer SQLAlchemy ni la tabla `events`. Consumido por `US-4.1.2` y toda la Iteración 2.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class NombreDeActividad:
    """Cómo se nombra una actividad: su título (puede ser vacío) y cuándo abrió (`US-13.2.4`)."""

    titulo: str
    fecha_apertura: datetime


@dataclass(frozen=True)
class EvaluacionDesempenoResumen:
    """Resumen de una `Evaluacion` finalizada, solo con lo que Analytics necesita.

    No expone el aggregate `Evaluacion` ajeno — mismo criterio de DTO propio que
    `MateriaDTO` (`entities/ports/materia_consulta_port.py` de Actividad Evaluativa).
    """

    evaluacion_id: UUID
    estudiante_id: UUID
    actividad_id: UUID
    materia_id: UUID
    finalizada_en: datetime
    cantidad_correctas: int
    cantidad_incorrectas: int
    cantidad_asignadas: int = 0
    """Preguntas que se le asignaron al iniciar (`US-MF-04b`). Una sin respuesta cuenta como
    incorrecta en el resultado final; `0` si el adaptador no la informa."""


@dataclass(frozen=True)
class ActividadResumen:
    """Metadatos mínimos de una actividad para resolver su roster aplicable (`US-ADJ-47`).

    `comisiones_ids` son las comisiones de la actividad; sin comisiones no es de ninguna
    (`US-RT-02`).
    """

    materia_id: UUID
    comisiones_ids: frozenset[UUID]


@dataclass(frozen=True)
class RespuestaVigente:
    """Una respuesta vigente (INV-AE-09) de una `Evaluacion` finalizada de una materia.

    `estudiante_id` viaja en la fila por fidelidad con `BC-analytics-modelo.md` §5, aunque
    `ObtenerTasaErrorPorTemaUseCase` (`US-4.2.4`) no lo necesite hoy — agrega solo por
    `pregunta_id` a nivel de materia/comisión.
    """

    pregunta_id: UUID
    estudiante_id: UUID
    es_correcta: bool


def agrupar_por_estudiante(
    resumenes: list[EvaluacionDesempenoResumen],
) -> dict[UUID, list[EvaluacionDesempenoResumen]]:
    """Reparte los resúmenes por estudiante, conservando su orden.

    Un estudiante sin evaluaciones finalizadas no tiene entrada.
    """
    grupos: dict[UUID, list[EvaluacionDesempenoResumen]] = {}
    for resumen in resumenes:
        grupos.setdefault(resumen.estudiante_id, []).append(resumen)
    return grupos


class EvaluacionDesempenoConsultaPort(ABC):
    """Consulta de solo lectura: evaluaciones finalizadas de los estudiantes, con su desempeño."""

    @abstractmethod
    def acotado_a(self, comisiones: frozenset[UUID] | None) -> EvaluacionDesempenoConsultaPort:
        """La misma consulta, contando solo lo rendido en actividades dirigidas a `comisiones`.

        Alcanza a `listar_evaluaciones_finalizadas` y `listar_respuestas_vigentes_de_materia`
        (`US-13.1.2`). `None` es sin acotar.
        """

    @abstractmethod
    async def listar_evaluaciones_finalizadas(
        self,
        estudiante_ids: list[UUID],
        materia_id: UUID | None,
    ) -> list[EvaluacionDesempenoResumen]:
        """Devuelve las `Evaluacion` finalizadas de esos estudiantes, en una sola consulta.

        Se pide por todos a la vez (`ADR-032`): quien arma un reporte de varios no consulta de a
        uno. Una lista vacía da una lista vacía, no «todos».

        Sin `materia_id`, devuelve las de todas las materias. Una `Evaluacion` sin evento
        `EvaluacionFinalizada` nunca aparece en el resultado — Analytics solo reporta sobre
        evaluaciones terminadas.
        """

    @abstractmethod
    async def listar_respuestas_vigentes_de_materia(
        self,
        materia_id: UUID,
        estudiante_ids: list[UUID] | None,
    ) -> list[RespuestaVigente]:
        """Devuelve las respuestas vigentes de toda `Evaluacion` finalizada de la materia.

        `estudiante_ids` acota el agregado a esos estudiantes (comisión elegida); `None` agrega
        todas las comisiones de la materia (`US-4.2.4`, RF-17). Materia sin `Evaluacion`
        finalizadas → lista vacía.
        """

    @abstractmethod
    async def listar_actividades_abiertas(self, materia_id: UUID, comision_id: UUID) -> list[UUID]:
        """Devuelve los `actividad_id` abiertos *ahora* y visibles a `comision_id` (RF-20).

        "Abierta ahora" es `fecha_apertura ≤ ahora ≤ fecha_cierre` y `cerrada_manualmente =
        False` — el estado *actual* de `ActividadEvaluativaPeriodoAbierto`, que puede haber
        cambiado por `PeriodoDisponibilidadModificado`/`ActividadEvaluativaCerrada` desde la
        creación. "Visible" es `comision_id ∈ comisiones_ids` (`US-RT-02`). Insumo de "actividades
        pendientes" en `ObtenerDesempenoPorComisionUseCase` (`US-ADJ-44`).
        """

    @abstractmethod
    async def obtener_titulos_actividades(self, actividad_ids: list[UUID]) -> dict[UUID, str]:
        """Resuelve el `titulo` *actual* de cada `actividad_id` (RF-21).

        `titulo` puede haber cambiado por `TituloActividadModificado` desde la creación — se
        reconstruye el stream completo, mismo criterio que `listar_actividades_abiertas`
        (`US-ADJ-44`). `actividad_ids` vacía devuelve `dict` vacío, sin consultar la base. Un
        id que no corresponde a ninguna actividad simplemente no aparece en el resultado.
        """

    @abstractmethod
    async def obtener_nombres_de_actividades(
        self, actividad_ids: list[UUID]
    ) -> dict[UUID, NombreDeActividad]:
        """Resuelve título *actual* y fecha de apertura de cada actividad (`US-13.2.4`).

        Sirve para nombrar las actividades de una cursada anterior, que ya no figuran entre las
        visibles del estudiante. Lista vacía devuelve `dict` vacío, sin consultar; un id sin
        actividad no aparece en el resultado.
        """

    @abstractmethod
    async def obtener_actividad_resumen(self, actividad_id: UUID) -> ActividadResumen | None:
        """Resuelve `materia_id`/`comisiones_ids` de una actividad, o `None` si no existe (RF-23).

        Insumo para resolver el roster aplicable de `ObtenerCompletitudPorActividadUseCase`
        (`US-ADJ-47`) — reusa el mismo cruce hacia `ActividadEvaluativaPeriodoAbierto` que
        `listar_actividades_abiertas` (`US-ADJ-44`).
        """

    @abstractmethod
    async def listar_estados_de_actividad(
        self, actividad_id: UUID, estudiante_ids: list[UUID]
    ) -> dict[UUID, str]:
        """Estado, en `actividad_id`, de la `Evaluacion` de cada uno de `estudiante_ids` (RF-23).

        Estado es `"en_curso"`, `"suspendida"` o `"finalizada"`. Un `estudiante_id` ausente del
        dict nunca inició esa actividad — "sin_iniciar" es responsabilidad del Use Case, no de
        este puerto.
        """
