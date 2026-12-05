"""Caso de uso: el Docente elimina una sesión en vivo que nunca inició (`US-MF-02`)."""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.entities.eliminacion import eliminar_sesion
from src.actividad_evaluativa.entities.errors import (
    ComisionNoAutorizada,
    ConcurrenciaOptimistaError,
)
from src.actividad_evaluativa.entities.ports.canal_tiempo_real_port import CanalTiempoRealPort
from src.actividad_evaluativa.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.actividad_evaluativa.use_cases.sesiones_en_vivo import SesionesEnVivo
from src.shared.entities.ports.reloj import Reloj


class EliminarSesionEnVivoUseCase:
    """Orquesta la eliminación lógica de una sesión: validación, persistencia y aviso."""

    def __init__(
        self,
        sesiones: SesionesEnVivo,
        canal: CanalTiempoRealPort,
        comision_consulta: ComisionConsultaPort,
        reloj: Reloj,
    ) -> None:
        """Recibe el acceso a las sesiones, el canal en vivo y el puerto de Comisión."""
        self._sesiones = sesiones
        self._canal = canal
        self._comision_consulta = comision_consulta
        self._reloj = reloj

    async def execute(self, sesion_id: UUID, docente_id: UUID | None = None) -> None:
        """Elimina la sesión y avisa a los conectados como en una cancelación.

        Levanta `SesionNoExiste` (también si ya estaba eliminada), `ComisionNoAutorizada` (misma
        regla que cancelar; `None` = Administrador) o `SesionYaIniciada`. Si otro comando ganó la
        carrera de escribir en el stream, reintenta una vez sobre el stream recargado. Publica
        recién después de persistir.
        """
        try:
            await self._eliminar(sesion_id, docente_id)
        except ConcurrenciaOptimistaError:
            await self._eliminar(sesion_id, docente_id)

        await self._canal.publicar(sesion_id, {"tipo": "sesion_cancelada"})

    async def _eliminar(self, sesion_id: UUID, docente_id: UUID | None) -> None:
        """Carga el stream, valida y agrega `SesionEnVivoEliminada`."""
        sesion, version = await self._sesiones.cargar(sesion_id)
        if docente_id is not None and not await self._comision_consulta.esta_asignado_a_comision(
            docente_id, sesion.comision_id
        ):
            raise ComisionNoAutorizada(sesion.comision_id)

        await self._sesiones.guardar(
            sesion_id, version, eliminar_sesion(sesion, self._reloj.ahora())
        )
