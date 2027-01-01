"""Adaptadores de las conexiones que van al revés del orden entre contextos (`ADR-033`).

Cada uno traduce la interfaz pública del contexto proveedor al puerto del consumidor.
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from src.actividad_evaluativa.publico import EvaluacionesDeActividad, UsoDePreguntas
from src.banco_preguntas.entities.ports.uso_de_materia_port import UsoDeMateriaPort
from src.banco_preguntas.entities.ports.uso_de_preguntas_port import (
    ActividadQueSortea,
    SesionEnVivoSinTerminar,
    UsoDePreguntasPort,
)
from src.banco_preguntas.publico import MateriasDeBanco
from src.identidad.entities.ports.evaluacion_consulta_port import (
    EvaluacionConsultaPort,
    TrabajoEnCurso,
)
from src.identidad.entities.ports.materia_port import MateriaDTO, MateriaPort
from src.identidad.entities.ports.uso_en_trabajos_port import UsoEnTrabajosPort
from src.identidad.publico import ComisionesDeIdentidad, CuentasDeIdentidad
from src.notificaciones.entities.ports.comision_consulta_port import (
    ComisionConsultaPort,
    DestinatarioNotificacion,
)
from src.shared.entities.ports.cuenta_activa_port import CuentaActivaPort
from src.trabajos_practicos.publico import UsoDeTrabajosPracticos


class MateriasDesdeBanco(MateriaPort):
    """`MateriaPort` de Identidad contestado por la interfaz pública de Banco de Preguntas."""

    def __init__(self, materias: MateriasDeBanco) -> None:
        """Recibe la interfaz de materias de Banco."""
        self._materias = materias

    async def obtener(self, materia_id: UUID) -> MateriaDTO | None:
        """Busca la materia por id, o `None` si no existe."""
        materia = await self._materias.obtener(materia_id)
        return (
            None
            if materia is None
            else MateriaDTO(id=materia.id, nombre=materia.nombre, activa=materia.activa)
        )


class EvaluacionesDesdeActividad(EvaluacionConsultaPort):
    """`EvaluacionConsultaPort` de Identidad contestado por la interfaz de Actividad Evaluativa."""

    def __init__(self, evaluaciones: EvaluacionesDeActividad) -> None:
        """Recibe la interfaz de evaluaciones de Actividad Evaluativa."""
        self._evaluaciones = evaluaciones

    async def tiene_evaluaciones(self, estudiante_id: UUID) -> bool:
        """Indica si el estudiante inició alguna vez una evaluación (cualquier estado)."""
        return await self._evaluaciones.estudiante_tiene_evaluaciones(estudiante_id)

    async def tiene_participaciones_en_vivo(self, estudiante_id: UUID) -> bool:
        """Indica si el estudiante figura en el ranking de alguna sesión en vivo."""
        return await self._evaluaciones.estudiante_participo_en_vivo(estudiante_id)

    async def comision_tiene_actividad(self, comision_id: UUID, materia_id: UUID) -> bool:
        """Indica si la comisión tiene alguna actividad o sesión en vivo, en cualquier estado."""
        return await self._evaluaciones.comision_tiene_actividad(comision_id, materia_id)

    async def titulos_sin_terminar(
        self, estudiante_id: UUID, comision_id: UUID, materia_id: UUID
    ) -> list[str]:
        """Actividades de la comisión que el estudiante empezó y no terminó."""
        return await self._evaluaciones.titulos_sin_terminar(estudiante_id, comision_id, materia_id)

    async def trabajo_en_curso(
        self, comision_id: UUID, materia_id: UUID, estudiantes_ids: list[UUID], ahora: datetime
    ) -> TrabajoEnCurso:
        """Evaluaciones, sesiones en vivo y actividades sin terminar de la comisión."""
        trabajo = await self._evaluaciones.trabajo_en_curso(
            comision_id, materia_id, estudiantes_ids, ahora
        )
        return TrabajoEnCurso(
            evaluaciones=trabajo.evaluaciones,
            sesiones=trabajo.sesiones,
            actividades=trabajo.actividades,
        )


class ComisionesDesdeIdentidad(ComisionConsultaPort):
    """`ComisionConsultaPort` de Notificaciones contestado por la interfaz pública de Identidad."""

    def __init__(self, comisiones: ComisionesDeIdentidad) -> None:
        """Recibe la interfaz de comisiones de Identidad."""
        self._comisiones = comisiones

    async def listar_comisiones_por_materia(self, materia_id: UUID) -> list[UUID]:
        """Lista los ids de las comisiones activas y abiertas de una materia (`US-MF-04a`)."""
        return [c.id for c in await self._comisiones.de_la_materia(materia_id) if not c.cerrada]

    async def listar_destinatarios(
        self, comision_ids: list[UUID]
    ) -> list[DestinatarioNotificacion]:
        """Roster combinado de las comisiones indicadas, con cada estudiante una sola vez."""
        destinatarios: dict[UUID, DestinatarioNotificacion] = {}
        for comision_id in comision_ids:
            for estudiante in await self._comisiones.destinatarios_de(comision_id):
                destinatarios.setdefault(
                    estudiante.id,
                    DestinatarioNotificacion(
                        estudiante_id=estudiante.id,
                        nombre=estudiante.nombre,
                        email=estudiante.email,
                    ),
                )
        return list(destinatarios.values())


class UsoDePreguntasDesdeActividad(UsoDePreguntasPort):
    """`UsoDePreguntasPort` de Banco contestado por la interfaz pública de Actividad Evaluativa."""

    def __init__(self, uso: UsoDePreguntas) -> None:
        """Recibe la interfaz de uso de preguntas de Actividad Evaluativa."""
        self._uso = uso

    async def actividades_que_pueden_iniciarse(self, materia_id: UUID) -> list[ActividadQueSortea]:
        """Actividades programadas o abiertas de la materia, con de dónde sortean."""
        return [
            ActividadQueSortea(a.titulo, a.cantidad_preguntas, a.unidad_tematica, a.tema)
            for a in await self._uso.actividades_que_pueden_iniciarse(materia_id)
        ]

    async def sesiones_sin_terminar_con(self, pregunta_id: UUID) -> list[SesionEnVivoSinTerminar]:
        """Sesiones en vivo en espera o en curso que tienen la pregunta."""
        return [
            SesionEnVivoSinTerminar(s.creada_en)
            for s in await self._uso.sesiones_sin_terminar_con(pregunta_id)
        ]


class UsoDesdeTrabajos(UsoEnTrabajosPort):
    """`UsoEnTrabajosPort` de Identidad contestado por la interfaz de Trabajos prácticos."""

    def __init__(self, uso: UsoDeTrabajosPracticos) -> None:
        """Recibe la interfaz de uso de Trabajos prácticos."""
        self._uso = uso

    async def tiene_trabajo_practico(self, comision_id: UUID) -> bool:
        """Si la comisión tiene un trabajo práctico aplicado."""
        return await self._uso.comision_tiene_trabajo(comision_id)

    async def cuenta_figura(self, usuario_id: UUID) -> bool:
        """Si la cuenta figura en algún trabajo práctico."""
        return await self._uso.cuenta_figura(usuario_id)


class UsoDeMateriaDesdeTrabajos(UsoDeMateriaPort):
    """`UsoDeMateriaPort` de Banco contestado por la interfaz de Trabajos prácticos."""

    def __init__(self, uso: UsoDeTrabajosPracticos) -> None:
        """Recibe la interfaz de uso de Trabajos prácticos."""
        self._uso = uso

    async def tiene_trabajos_practicos(self, materia_id: UUID) -> bool:
        """Si la materia tiene algún trabajo práctico."""
        return await self._uso.materia_tiene_trabajos(materia_id)


class CuentaActivaDesdeIdentidad(CuentaActivaPort):
    """`CuentaActivaPort` de `shared` contestado por la interfaz pública de Identidad."""

    def __init__(self, cuentas: CuentasDeIdentidad) -> None:
        """Recibe la interfaz de cuentas de Identidad."""
        self._cuentas = cuentas

    async def esta_activa(self, usuario_id: UUID) -> bool:
        """Si la cuenta existe y no está deshabilitada."""
        return await self._cuentas.esta_activa(usuario_id)
