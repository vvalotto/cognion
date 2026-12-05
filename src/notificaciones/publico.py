"""Interfaz pública de Notificaciones (`ADR-033`, `US-12.4.3`).

Lo único de este contexto que otros pueden importar. Los avisos de actividades necesitan saber
quiénes son los destinatarios de una comisión, que contesta Identidad por la conexión de
`frameworks/conexiones.py`; el consumidor no ve ese detalle. Un fallo de envío nunca se propaga.
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.notificaciones.frameworks.adapters.smtp_canal_envio import SmtpCanalEnvio
from src.notificaciones.frameworks.conexiones import COMISIONES
from src.notificaciones.use_cases.notificar_apertura import NotificarAperturaUseCase
from src.notificaciones.use_cases.notificar_cierre import NotificarCierreUseCase
from src.notificaciones.use_cases.notificar_eliminacion import NotificarEliminacionUseCase


class AvisosDeNotificaciones:
    """Avisos de apertura, cierre y eliminación de una actividad de período abierto."""

    def __init__(self, session: AsyncSession) -> None:
        """Usa la sesión del consumidor para resolver los destinatarios."""
        canal = SmtpCanalEnvio()
        self._apertura = NotificarAperturaUseCase(COMISIONES.obtener(session), canal)
        self._cierre = NotificarCierreUseCase(COMISIONES.obtener(session), canal)
        self._eliminacion = NotificarEliminacionUseCase(COMISIONES.obtener(session), canal)

    async def avisar_apertura(
        self,
        actividad_id: UUID,
        materia_id: UUID,
        materia_nombre: str,
        titulo: str,
        fecha_apertura: datetime,
        fecha_cierre: datetime,
        comisiones_ids: list[UUID],
    ) -> None:
        """Avisa por email a los estudiantes que la actividad abrió; nunca lanza."""
        await self._apertura.execute(
            actividad_id,
            materia_id,
            materia_nombre,
            titulo,
            fecha_apertura,
            fecha_cierre,
            comisiones_ids,
        )

    async def avisar_cierre(
        self,
        actividad_id: UUID,
        materia_id: UUID,
        materia_nombre: str,
        titulo: str,
        comisiones_ids: list[UUID],
    ) -> None:
        """Avisa por email a los estudiantes que la actividad cerró; nunca lanza."""
        await self._cierre.execute(actividad_id, materia_id, materia_nombre, titulo, comisiones_ids)

    async def avisar_eliminacion(
        self,
        actividad_id: UUID,
        materia_id: UUID,
        materia_nombre: str,
        titulo: str,
        comisiones_ids: list[UUID],
    ) -> None:
        """Avisa por email a los estudiantes que la actividad se eliminó; nunca lanza."""
        await self._eliminacion.execute(
            actividad_id, materia_id, materia_nombre, titulo, comisiones_ids
        )


class EmailsDeNotificaciones:
    """Envío de un email suelto, con el texto ya armado por quien lo pide."""

    def __init__(self) -> None:
        """Arma el canal de envío."""
        self._canal = SmtpCanalEnvio()

    async def enviar(self, destinatario: str, asunto: str, cuerpo: str) -> None:
        """Envía el email; no captura excepciones (lo decide quien lo pide)."""
        await self._canal.enviar(destinatario, asunto, cuerpo)
