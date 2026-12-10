"""Lectura del componente de período abierto de una comisión cerrada (`US-MF-04b`)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from uuid import UUID

from src.analytics.entities.calculo.componentes import EvaluacionRealizada
from src.analytics.entities.ports.actividades_de_comision_consulta_port import (
    ActividadesDeComisionConsultaPort,
)
from src.analytics.entities.ports.comision_consulta_port import CierreDeComision
from src.analytics.entities.ports.evaluacion_desempeno_consulta_port import (
    EvaluacionDesempenoConsultaPort,
    EvaluacionDesempenoResumen,
    agrupar_por_estudiante,
)
from src.analytics.entities.resultado_de_cierre import ActividadConsiderada
from src.shared.entities.ports.reloj import Reloj


@dataclass(frozen=True)
class PeriodoAbiertoDeCierre:
    """Las actividades de la comisión y lo que cada estudiante hizo en ellas."""

    actividades: tuple[ActividadConsiderada, ...]
    realizadas: dict[UUID, list[EvaluacionRealizada]]


class LectorDePeriodoAbierto:
    """Lee las actividades de la comisión y sus evaluaciones finalizadas."""

    def __init__(
        self,
        actividades_consulta: ActividadesDeComisionConsultaPort,
        evaluacion_consulta: EvaluacionDesempenoConsultaPort,
        reloj: Reloj,
    ) -> None:
        """Recibe los dos puertos de lectura y el reloj que dice qué actividades ya terminaron."""
        self._actividades = actividades_consulta
        self._evaluaciones = evaluacion_consulta
        self._reloj = reloj

    async def leer(
        self, cierre: CierreDeComision, estudiante_ids: Sequence[UUID]
    ) -> PeriodoAbiertoDeCierre:
        """Actividades terminadas de la comisión y evaluaciones finalizadas en ellas (`US-RT-03`)."""
        materia_id = cierre.materia_id
        actividades = await self._actividades.listar_actividades_de_comision(
            materia_id, cierre.comision_id, self._reloj.ahora()
        )
        finalizadas = await self._evaluaciones.listar_evaluaciones_finalizadas(
            list(estudiante_ids), materia_id
        )
        ids = {actividad.id for actividad in actividades}
        return PeriodoAbiertoDeCierre(
            actividades=tuple(ActividadConsiderada(a.id, a.titulo) for a in actividades),
            realizadas={
                estudiante_id: [_realizada(r) for r in resumenes if r.actividad_id in ids]
                for estudiante_id, resumenes in agrupar_por_estudiante(finalizadas).items()
            },
        )


def _realizada(resumen: EvaluacionDesempenoResumen) -> EvaluacionRealizada:
    """El total son las preguntas asignadas: una sin responder cuenta como incorrecta."""
    return EvaluacionRealizada(
        actividad_id=resumen.actividad_id,
        cantidad_correctas=resumen.cantidad_correctas,
        cantidad_total=max(
            resumen.cantidad_asignadas,
            resumen.cantidad_correctas + resumen.cantidad_incorrectas,
        ),
    )
