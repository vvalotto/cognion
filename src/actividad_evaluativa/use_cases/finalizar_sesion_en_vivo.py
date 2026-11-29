"""Caso de uso: el Docente finaliza la sesión en vivo y todos ven el ranking (US-6.2.7)."""

from __future__ import annotations

from dataclasses import replace
from typing import Any
from uuid import UUID

from src.actividad_evaluativa.entities.actividad_evaluativa_en_vivo import (
    ActividadEvaluativaEnVivo,
)
from src.actividad_evaluativa.entities.errors import (
    ConcurrenciaOptimistaError,
    SesionYaFinalizada,
)
from src.actividad_evaluativa.entities.ports.canal_tiempo_real_port import CanalTiempoRealPort
from src.actividad_evaluativa.entities.ports.estudiante_consulta_port import (
    EstudianteConsultaPort,
)
from src.actividad_evaluativa.entities.ports.proyecciones_en_vivo_port import (
    ParticipanteEnRanking,
    ProyeccionesEnVivoQueryPort,
)
from src.actividad_evaluativa.use_cases._resolucion_nombres import resolver_nombres
from src.actividad_evaluativa.use_cases.sesiones_en_vivo import SesionesEnVivo
from src.actividad_evaluativa.use_cases.verificar_autorizacion_comision import (
    VerificarAutorizacionComisionService,
)
from src.shared.entities.ports.reloj import Reloj


def _mensaje_final(ranking: list[ParticipanteEnRanking]) -> dict[str, Any]:
    """Arma el broadcast de cierre de la sesión con el ranking final (§16)."""
    return {
        "tipo": "sesion_finalizada",
        "ranking": [
            {
                "posicion": r.posicion,
                "estudiante_id": str(r.estudiante_id),
                "puntaje_acumulado": r.puntaje_acumulado,
                "nombre": r.nombre,
            }
            for r in ranking
        ],
    }


class FinalizarSesionEnVivoUseCase:
    """Orquesta la finalización: validación, persistencia y broadcast del ranking final."""

    def __init__(
        self,
        sesiones: SesionesEnVivo,
        proyecciones: ProyeccionesEnVivoQueryPort,
        canal: CanalTiempoRealPort,
        estudiante_consulta: EstudianteConsultaPort,
        autorizacion: VerificarAutorizacionComisionService,
        reloj: Reloj,
    ) -> None:
        """Recibe el acceso a las sesiones, las proyecciones, el canal y las consultas de Identidad.

        Recibe también el servicio de autorización por Comisión.
        """
        self._sesiones = sesiones
        self._proyecciones = proyecciones
        self._canal = canal
        self._estudiante_consulta = estudiante_consulta
        self._autorizacion = autorizacion
        self._reloj = reloj

    async def execute(
        self, sesion_id: UUID, docente_id: UUID | None = None
    ) -> ActividadEvaluativaEnVivo:
        """Finaliza la sesión y transmite el ranking final a todos los conectados.

        Levanta `SesionNoExiste`, `ComisionNoAutorizada` (403) si `docente_id` no está
        asignado a la Comisión de la sesión (`US-ADJ-57`; `None` = Administrador, sin
        chequeo), `SesionYaFinalizada` (incluida la carrera de dos finalizaciones simultáneas,
        que el chequeo optimista resuelve dejando ganar a una), `SesionNoEnCurso` o
        `PreguntaActualNoCerrada`. Publica recién después de persistir.
        """
        sesion, version = await self._sesiones.cargar(sesion_id)
        await self._autorizacion.verificar_comision(docente_id, sesion.comision_id)

        evento = sesion.finalizar(self._reloj.ahora())

        try:
            await self._sesiones.guardar(sesion_id, version, evento)
        except ConcurrenciaOptimistaError as exc:
            raise SesionYaFinalizada(sesion_id) from exc

        ranking = await self._proyecciones.ranking(sesion_id)
        nombres = await resolver_nombres(
            self._estudiante_consulta, (r.estudiante_id for r in ranking)
        )
        ranking_con_nombre = [replace(r, nombre=nombres[r.estudiante_id]) for r in ranking]
        await self._canal.publicar(sesion_id, _mensaje_final(ranking_con_nombre))
        return sesion
