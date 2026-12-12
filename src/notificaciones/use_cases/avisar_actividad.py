"""Caso de uso: aviso por email de una actividad (apertura, cierre o eliminación), `US-RT-06`."""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID

from src.notificaciones.entities.aviso_de_actividad import AvisoDeActividad
from src.notificaciones.entities.mensaje_de_aviso import redactar
from src.notificaciones.entities.ports.canal_envio_port import CanalEnvioPort
from src.notificaciones.entities.ports.comision_consulta_port import (
    ComisionConsultaPort,
    DestinatarioNotificacion,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class _Envio:
    """Lo que hay que mandar: a quiénes, con qué texto y de qué aviso viene."""

    materia_id: UUID
    origen: str
    destinatarios: list[DestinatarioNotificacion]
    asunto: str
    cuerpo: str

    async def enviar_a(self, canal: CanalEnvioPort, destinatario: DestinatarioNotificacion) -> None:
        """Envía a un destinatario; si falla lo registra y sigue con los demás."""
        try:
            await canal.enviar(destinatario.email, self.asunto, self.cuerpo, self.materia_id)
        except Exception:  # pylint: disable=broad-except
            logger.warning(
                "Fallo al enviar el aviso de %s a %s",
                self.origen,
                destinatario.descripcion,
                exc_info=True,
            )


def _ahora() -> datetime:
    return datetime.now(UTC)


class AvisarActividadUseCase:
    """Resuelve los destinatarios y envía el aviso; nunca lanza.

    Quien lo invoca ya guardó el evento de la actividad: ninguna falla de este contexto puede
    verse como un error de la operación (`BC-notificaciones-modelo.md` §5/§6).
    """

    def __init__(
        self,
        comision_consulta: ComisionConsultaPort,
        canal_envio: CanalEnvioPort,
        reloj: Callable[[], datetime] = _ahora,
    ) -> None:
        """Recibe la consulta de destinatarios, el canal de envío y el reloj."""
        self._comision_consulta = comision_consulta
        self._canal_envio = canal_envio
        self._reloj = reloj

    async def execute(self, aviso: AvisoDeActividad) -> None:
        """Envía el aviso a cada destinatario; los fallos se registran y no cortan a los demás."""
        try:
            envio = await self._preparar(aviso)
        except Exception:  # pylint: disable=broad-except
            logger.warning(
                "Fallo al resolver los destinatarios del aviso de %s",
                aviso.descripcion,
                exc_info=True,
            )
            return
        for destinatario in envio.destinatarios:
            await envio.enviar_a(self._canal_envio, destinatario)

    async def _preparar(self, aviso: AvisoDeActividad) -> _Envio:
        """Resuelve los destinatarios y redacta el correo."""
        destinatarios = await self._destinatarios(aviso)
        asunto, cuerpo = redactar(aviso, self._reloj())
        return _Envio(aviso.materia_id, aviso.descripcion, destinatarios, asunto, cuerpo)

    async def _destinatarios(self, aviso: AvisoDeActividad) -> list[DestinatarioNotificacion]:
        """Las comisiones indicadas o, si no hay, las activas de la materia."""
        comisiones: list[UUID] = aviso.comisiones_ids or (
            await self._comision_consulta.listar_comisiones_por_materia(aviso.materia_id)
        )
        if not comisiones:
            return []
        return await self._comision_consulta.listar_destinatarios(comisiones)
