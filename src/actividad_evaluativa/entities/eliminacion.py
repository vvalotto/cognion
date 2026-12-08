"""Qué actividades se pueden eliminar: solo las que nadie inició (`US-MF-02`).

Regla aparte de los agregados, como la conducción de la pregunta: eliminar no cambia el estado de
algo que sigue existiendo, lo hace desaparecer.
"""

from __future__ import annotations

from datetime import datetime

from src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo import (
    ActividadEvaluativaEnVivo,
    EstadoSesionEnVivo,
)
from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
)
from src.actividad_evaluativa.entities.errors import ActividadConEvaluaciones, SesionYaIniciada
from src.actividad_evaluativa.entities.eventos import ActividadEvaluativaEliminada
from src.actividad_evaluativa.entities.eventos_en_vivo import SesionEnVivoEliminada


def eliminar_actividad(
    actividad: ActividadEvaluativaPeriodoAbierto, cantidad_evaluaciones: int, ahora: datetime
) -> ActividadEvaluativaEliminada:
    """Descarta una actividad sin uso, en cualquier estado.

    Levanta `ActividadConEvaluaciones` si hay alguna evaluación, activa o finalizada.
    """
    if cantidad_evaluaciones > 0:
        raise ActividadConEvaluaciones(actividad.id)
    return ActividadEvaluativaEliminada(actividad_id=actividad.id, ocurrido_en=ahora)


def admite_aviso_de_eliminacion(
    actividad: ActividadEvaluativaPeriodoAbierto, ahora: datetime
) -> bool:
    """Solo una actividad ni cerrada ni vencida avisa a los estudiantes al eliminarse."""
    return not actividad.cerrada_manualmente and actividad.fecha_cierre > ahora


def eliminar_sesion(sesion: ActividadEvaluativaEnVivo, ahora: datetime) -> SesionEnVivoEliminada:
    """Descarta una sesión que nunca se inició: `EnEspera` o `Cancelada`.

    Levanta `SesionYaIniciada` si ya está `EnCurso` o `Finalizada`.
    """
    if sesion.estado not in (EstadoSesionEnVivo.EN_ESPERA, EstadoSesionEnVivo.CANCELADA):
        raise SesionYaIniciada(sesion.id)
    return SesionEnVivoEliminada(sesion_id=sesion.id, ocurrido_en=ahora)
