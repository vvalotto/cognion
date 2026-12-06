"""Caso de uso: actividades visibles para el Estudiante, con estado por-estudiante (`US-3.4.5`)."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import UTC, datetime
from uuid import UUID

from src.actividad_evaluativa.entities.evaluacion import Evaluacion
from src.actividad_evaluativa.entities.ports.actividad_query_port import (
    ActividadQueryPort,
    ActividadResumen,
)
from src.actividad_evaluativa.entities.ports.estudiante_consulta_port import (
    EstudianteConsultaPort,
)
from src.actividad_evaluativa.entities.ports.evaluacion_estudiante_query_port import (
    EvaluacionEstudianteQueryPort,
)

EstadoVisible = str
"""`"pendiente" | "todavia_no_abrio" | "cerrada" | "finalizada"` (ver `_estado_para`)."""


@dataclass(frozen=True)
class ActividadVisible:
    """Resumen de una actividad más el estado desde la perspectiva del Estudiante autenticado."""

    id: UUID
    materia_id: UUID
    titulo: str
    fecha_apertura: datetime
    fecha_cierre: datetime
    estado: EstadoVisible
    evaluacion_id: UUID | None
    """El id de la `Evaluacion` Finalizada del Estudiante, para navegar a su revisión; `None`
    en cualquier otro estado."""
    comision_cerrada: bool = False
    """Si la comisión del Estudiante está cerrada: no puede iniciar la actividad (`US-MF-04a`)."""


class ListarActividadesVisiblesUseCase:
    """Extiende `ListarActividadesUseCase` (`US-3.4.2`) con el estado por-estudiante."""

    def __init__(
        self,
        actividad_query: ActividadQueryPort,
        evaluacion_query: EvaluacionEstudianteQueryPort,
        estudiante_consulta: EstudianteConsultaPort,
    ) -> None:
        """Recibe los puertos de consulta de actividades, evaluaciones finalizadas y Estudiante."""
        self._actividad_query = actividad_query
        self._evaluacion_query = evaluacion_query
        self._estudiante_consulta = estudiante_consulta

    async def execute(self, materia_id: UUID, estudiante_id: UUID) -> list[ActividadVisible]:
        """Devuelve cada actividad de `materia_id` con el `Badge` del Estudiante `estudiante_id`.

        Una actividad con `comisiones_ids` no vacío solo es visible para un Estudiante de una
        de esas Comisiones — `comisiones_ids` vacío (default) sigue siendo visible para
        cualquier Comisión de la Materia, mismo comportamiento que antes de que existiera este
        campo.
        """
        comision_estudiante = await self._estudiante_consulta.obtener_comision_id(estudiante_id)
        resumenes = [
            resumen
            for resumen in await self._actividad_query.listar_por_materia(materia_id)
            if not resumen.comisiones_ids or comision_estudiante in resumen.comisiones_ids
        ]
        evaluacion_id_por_actividad = {
            resumen.id: Evaluacion.id_para(resumen.id, estudiante_id) for resumen in resumenes
        }
        finalizadas = await self._evaluacion_query.existentes_finalizadas(
            list(evaluacion_id_por_actividad.values())
        )

        ahora = datetime.now(UTC)
        comision_cerrada = await self._estudiante_consulta.comision_esta_cerrada(estudiante_id)
        return [
            replace(
                _a_visible(resumen, evaluacion_id_por_actividad[resumen.id], finalizadas, ahora),
                comision_cerrada=comision_cerrada,
            )
            for resumen in resumenes
        ]


def _a_visible(
    resumen: ActividadResumen, evaluacion_id: UUID, finalizadas: set[UUID], ahora: datetime
) -> ActividadVisible:
    """Arma un `ActividadVisible`, extraída para mantener `execute` legible sin sesión de BD."""
    finalizada = evaluacion_id in finalizadas
    return ActividadVisible(
        id=resumen.id,
        materia_id=resumen.materia_id,
        titulo=resumen.titulo,
        fecha_apertura=resumen.fecha_apertura,
        fecha_cierre=resumen.fecha_cierre,
        estado=_estado_para(resumen, finalizada, ahora),
        evaluacion_id=evaluacion_id if finalizada else None,
    )


def _estado_para(resumen: ActividadResumen, finalizada: bool, ahora: datetime) -> EstadoVisible:
    """Deriva el `Badge` del Estudiante, en este orden de prioridad (`US-ADJ-61`).

    `"finalizada"` si ya tiene una `Evaluacion` `Finalizada` (gana siempre: la revisión sigue
    disponible aunque el período haya cerrado, RF-13); `"cerrada"` si la actividad se cerró a
    mano o venció su `fecha_cierre` sin que el Estudiante la rindiera — mismo criterio que
    `actividades_router._estado_actividad` del lado del Docente; `"todavia_no_abrio"` con
    `fecha_apertura` futura; `"pendiente"` solo dentro del período vigente.
    """
    if finalizada:
        return "finalizada"
    if resumen.cerrada_manualmente or resumen.fecha_cierre <= ahora:
        return "cerrada"
    if resumen.fecha_apertura > ahora:
        return "todavia_no_abrio"
    return "pendiente"
