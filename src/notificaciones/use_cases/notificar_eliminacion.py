"""Caso de uso: aviso de una actividad eliminada antes de que nadie la iniciara (`US-MF-02`)."""

from __future__ import annotations

import logging
from uuid import UUID

from src.notificaciones.entities.ports.canal_envio_port import CanalEnvioPort
from src.notificaciones.entities.ports.comision_consulta_port import ComisionConsultaPort

logger = logging.getLogger(__name__)


class NotificarEliminacionUseCase:
    """Resuelve destinatarios y envía el email de eliminación; nunca lanza."""

    def __init__(
        self, comision_consulta: ComisionConsultaPort, canal_envio: CanalEnvioPort
    ) -> None:
        """Recibe el puerto de resolución de destinatarios y el canal de envío de email."""
        self._comision_consulta = comision_consulta
        self._canal_envio = canal_envio

    async def execute(
        self,
        actividad_id: UUID,
        materia_id: UUID,
        materia_nombre: str,
        titulo: str,
        comisiones_ids: list[UUID],
    ) -> None:
        """Envía un email a los mismos destinatarios que la apertura.

        `comisiones_ids` vacío resuelve todas las comisiones activas de la materia. Un fallo de
        envío a un destinatario se loguea y no aborta el resto.
        """
        comisiones = comisiones_ids or (
            await self._comision_consulta.listar_comisiones_por_materia(materia_id)
        )
        if not comisiones:
            return
        destinatarios = await self._comision_consulta.listar_destinatarios(comisiones)

        asunto = f"Actividad eliminada: {titulo}"
        cuerpo = (
            "Se eliminó la siguiente actividad de evaluación. No hace falta que la rindas.\n\n"
            f"Materia: {materia_nombre}\n"
            f"Título: {titulo}\n"
        )

        for destinatario in destinatarios:
            try:
                await self._canal_envio.enviar(destinatario.email, asunto, cuerpo, materia_id)
            except Exception:  # pylint: disable=broad-except
                logger.warning(
                    "Fallo al enviar notificación de eliminación de actividad %s a estudiante %s "
                    "(%s)",
                    actividad_id,
                    destinatario.estudiante_id,
                    destinatario.email,
                    exc_info=True,
                )
