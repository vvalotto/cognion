"""Reglas comunes a toda baja de una inscripción (`US-13.2.3`, `US-13.3.1`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.comision import Comision
from src.identidad.entities.errors import TieneEvaluacionSinTerminar
from src.identidad.entities.ports.evaluacion_consulta_port import EvaluacionConsultaPort


async def exigir_baja_posible(
    comision: Comision,
    evaluaciones: EvaluacionConsultaPort,
    estudiante_id: UUID,
    *,
    propia: bool = True,
) -> None:
    """La cursada sigue abierta y el estudiante no dejó nada a medias en ella.

    Levanta `ComisionCerrada`/`ComisionDeshabilitada` o `TieneEvaluacionSinTerminar`; `propia`
    dice si quien pide la baja es el propio estudiante, para redactar el mensaje.
    """
    comision.exigir_admite_estudiantes()
    sin_terminar = await evaluaciones.titulos_sin_terminar(
        estudiante_id, comision.id, comision.materia_id
    )
    if sin_terminar:
        raise TieneEvaluacionSinTerminar(comision.id, sin_terminar, propia=propia)
