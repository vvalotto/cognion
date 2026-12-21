"""Caso de uso: desempeño del Estudiante en una materia, detalle y acumulado (`US-4.1.2`).

`US-ADJ-56` suma las sesiones en vivo `Finalizada` en las que participó, en una sección propia
que no se mezcla con el acumulado de período abierto (`resumen` no cambia).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.analytics.entities.errors import ComisionNoAutorizada, MateriaNoAutorizada
from src.analytics.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.analytics.entities.ports.evaluacion_desempeno_consulta_port import (
    EvaluacionDesempenoConsultaPort,
    EvaluacionDesempenoResumen,
    NombreDeActividad,
)
from src.analytics.entities.ports.sesion_en_vivo_desempeno_consulta_port import (
    SesionEnVivoDesempenoConsultaPort,
)


@dataclass(frozen=True)
class EvaluacionDetalle:
    """Fila de detalle de una `Evaluacion` finalizada, como la expone el puerto de `US-4.1.1`."""

    evaluacion_id: UUID
    actividad_id: UUID
    finalizada_en: datetime
    cantidad_correctas: int
    cantidad_incorrectas: int
    actividad_titulo: str = ""
    actividad_apertura: datetime | None = None


@dataclass(frozen=True)
class ResumenDesempeno:
    """Acumulado sobre todas las `Evaluacion` finalizadas devueltas por el detalle."""

    total_correctas: int
    total_incorrectas: int
    porcentaje_acierto: int
    cantidad_evaluaciones: int


@dataclass(frozen=True)
class SesionEnVivoDetalle:
    """Fila de detalle de una sesión en vivo `Finalizada` en la que participó el Estudiante."""

    sesion_id: UUID
    comision_horario: str
    finalizada_en: datetime
    cantidad_preguntas: int
    cantidad_correctas: int
    cantidad_incorrectas: int
    puntaje_final: int
    posicion: int
    total_participantes: int


@dataclass(frozen=True)
class DesempenoEstudiante:
    """Respuesta completa que pide RF-15: detalle fila por fila y resumen acumulado.

    `sesiones_en_vivo` (`US-ADJ-56`) no participa de `resumen` — período abierto y modo en vivo
    se muestran separados, decisión de Víctor.
    """

    evaluaciones: list[EvaluacionDetalle]
    resumen: ResumenDesempeno
    sesiones_en_vivo: list[SesionEnVivoDetalle]


class ObtenerDesempenoEstudianteUseCase:
    """Arma el desempeño de un Estudiante en una materia a partir de una única lectura.

    Compone `EvaluacionDesempenoConsultaPort.listar_evaluaciones_finalizadas` (`US-4.1.1`) sin
    una segunda fuente para el acumulado (`BC-analytics-modelo.md` §6, hot spot 3).
    `SesionEnVivoDesempenoConsultaPort` (`US-ADJ-56`) y `ComisionConsultaPort` (para el nombre de
    la comisión, `horario`) alimentan la sección aparte de sesiones en vivo.
    """

    def __init__(
        self,
        evaluacion_desempeno_consulta: EvaluacionDesempenoConsultaPort,
        sesion_en_vivo_desempeno_consulta: SesionEnVivoDesempenoConsultaPort,
        comision_consulta: ComisionConsultaPort,
    ) -> None:
        """Recibe los puertos de consulta de desempeño de período abierto, en vivo y comisión."""
        self._evaluacion_desempeno_consulta = evaluacion_desempeno_consulta
        self._sesion_en_vivo_desempeno_consulta = sesion_en_vivo_desempeno_consulta
        self._comision_consulta = comision_consulta

    async def execute(
        self,
        estudiante_id: UUID,
        materia_id: UUID,
        docente_id: UUID | None = None,
        comision_id: UUID | None = None,
    ) -> DesempenoEstudiante:
        """Devuelve el detalle ordenado por `finalizada_en` descendente y el resumen acumulado.

        Con `docente_id` solo entra lo de sus Comisiones en `materia_id`, y levanta
        `MateriaNoAutorizada` si no tiene ninguna (`US-ADJ-57`, `US-13.1.2`). Sin `docente_id`
        (llamada del propio Estudiante) entra todo, o solo lo de `comision_id` si lo indica:
        levanta `ComisionNoAutorizada` si nunca estuvo inscripto en ella.
        """
        if docente_id is not None:
            comisiones: frozenset[UUID] | None = await self._comisiones_de(docente_id, materia_id)
        else:
            comisiones = await self._cursada(estudiante_id, comision_id)
        resumenes = await self._evaluacion_desempeno_consulta.acotado_a(
            comisiones
        ).listar_evaluaciones_finalizadas([estudiante_id], materia_id)
        ordenados = sorted(resumenes, key=lambda r: r.finalizada_en, reverse=True)
        nombres = await self._evaluacion_desempeno_consulta.obtener_nombres_de_actividades(
            list({r.actividad_id for r in ordenados})
        )
        evaluaciones = [_detalle_de(r, nombres.get(r.actividad_id)) for r in ordenados]
        sesiones_en_vivo = await self._sesiones_en_vivo(estudiante_id, materia_id, comisiones)
        return DesempenoEstudiante(
            evaluaciones=evaluaciones,
            resumen=_resumen_de(evaluaciones),
            sesiones_en_vivo=sesiones_en_vivo,
        )

    async def _comisiones_de(self, docente_id: UUID, materia_id: UUID) -> frozenset[UUID]:
        """Comisiones del Docente en la materia; levanta `MateriaNoAutorizada` si no tiene."""
        propias = await self._comision_consulta.comisiones_del_docente(docente_id, materia_id)
        if not propias:
            raise MateriaNoAutorizada(materia_id)
        return propias

    async def _cursada(
        self, estudiante_id: UUID, comision_id: UUID | None
    ) -> frozenset[UUID] | None:
        """La Comisión pedida por el Estudiante, o `None` (sin acotar) si no pidió ninguna."""
        if comision_id is None:
            return None
        if not await self._comision_consulta.estudiante_estuvo_en(estudiante_id, comision_id):
            raise ComisionNoAutorizada(comision_id)
        return frozenset({comision_id})

    async def _sesiones_en_vivo(
        self, estudiante_id: UUID, materia_id: UUID, visibles: frozenset[UUID] | None
    ) -> list[SesionEnVivoDetalle]:
        """Arma el detalle de sesiones en vivo, resolviendo el horario de cada comisión."""
        resumenes = await self._sesion_en_vivo_desempeno_consulta.listar_sesiones_finalizadas(
            estudiante_id, materia_id
        )
        comisiones = await self._comision_consulta.listar_comisiones_por_materia(materia_id)
        horario_por_comision = {comision.id: comision.horario for comision in comisiones}
        ordenados = sorted(
            (r for r in resumenes if visibles is None or r.comision_id in visibles),
            key=lambda r: r.finalizada_en,
            reverse=True,
        )
        return [
            SesionEnVivoDetalle(
                sesion_id=r.sesion_id,
                comision_horario=horario_por_comision.get(r.comision_id, ""),
                finalizada_en=r.finalizada_en,
                cantidad_preguntas=r.cantidad_preguntas,
                cantidad_correctas=r.cantidad_correctas,
                cantidad_incorrectas=r.cantidad_incorrectas,
                puntaje_final=r.puntaje_final,
                posicion=r.posicion,
                total_participantes=r.total_participantes,
            )
            for r in ordenados
        ]


def _detalle_de(
    resumen: EvaluacionDesempenoResumen, nombre: NombreDeActividad | None
) -> EvaluacionDetalle:
    return EvaluacionDetalle(
        evaluacion_id=resumen.evaluacion_id,
        actividad_id=resumen.actividad_id,
        finalizada_en=resumen.finalizada_en,
        cantidad_correctas=resumen.cantidad_correctas,
        cantidad_incorrectas=resumen.cantidad_incorrectas,
        actividad_titulo=nombre.titulo if nombre else "",
        actividad_apertura=nombre.fecha_apertura if nombre else None,
    )


def _resumen_de(evaluaciones: list[EvaluacionDetalle]) -> ResumenDesempeno:
    """Suma correctas/incorrectas de las evaluaciones; `porcentaje_acierto` en `0` sin datos."""
    total_correctas = sum(e.cantidad_correctas for e in evaluaciones)
    total_incorrectas = sum(e.cantidad_incorrectas for e in evaluaciones)
    total_respuestas = total_correctas + total_incorrectas
    porcentaje_acierto = (
        round(100 * total_correctas / total_respuestas) if total_respuestas > 0 else 0
    )
    return ResumenDesempeno(
        total_correctas=total_correctas,
        total_incorrectas=total_incorrectas,
        porcentaje_acierto=porcentaje_acierto,
        cantidad_evaluaciones=len(evaluaciones),
    )
