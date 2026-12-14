"""Interfaz pública de Notificaciones (`ADR-033`, `US-12.4.3`).

Lo único de este contexto que otros pueden importar. Los avisos de actividades necesitan saber
quiénes son los destinatarios de una comisión, que contesta Identidad por la conexión de
`frameworks/conexiones.py`; el consumidor no ve ese detalle. Un fallo de envío nunca se propaga.
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.notificaciones.entities.aviso_de_actividad import AvisoDeActividad, TipoDeAviso
from src.notificaciones.frameworks.adapters.smtp_canal_envio import SmtpCanalEnvio
from src.notificaciones.frameworks.conexiones import COMISIONES
from src.notificaciones.use_cases.avisar_actividad import AvisarActividadUseCase


class AvisosDeNotificaciones:
    """Avisos de apertura, cierre y eliminación de una actividad de período abierto."""

    def __init__(self, session: AsyncSession) -> None:
        """Usa la sesión del consumidor para resolver los destinatarios."""
        self._avisar = AvisarActividadUseCase(
            COMISIONES.obtener(session), SmtpCanalEnvio(fuera_del_request=True)
        )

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
        await self._avisar.execute(
            AvisoDeActividad(
                TipoDeAviso.APERTURA,
                actividad_id,
                materia_id,
                materia_nombre,
                titulo,
                comisiones_ids,
                fecha_apertura,
                fecha_cierre,
            )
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
        await self._avisar.execute(
            AvisoDeActividad(
                TipoDeAviso.CIERRE, actividad_id, materia_id, materia_nombre, titulo, comisiones_ids
            )
        )

    async def avisar_eliminacion(
        self,
        actividad_id: UUID,
        materia_id: UUID,
        materia_nombre: str,
        titulo: str,
        comisiones_ids: list[UUID],
    ) -> None:
        """Avisa por email a los estudiantes que la actividad se eliminó; nunca lanza."""
        await self._avisar.execute(
            AvisoDeActividad(
                TipoDeAviso.ELIMINACION,
                actividad_id,
                materia_id,
                materia_nombre,
                titulo,
                comisiones_ids,
            )
        )


class EmailsDeNotificaciones:
    """Envío de un email suelto, con el texto ya armado por quien lo pide."""

    def __init__(self) -> None:
        """Arma el canal de envío."""
        self._canal = SmtpCanalEnvio(fuera_del_request=True)

    async def enviar(self, destinatario: str, asunto: str, cuerpo: str) -> None:
        """Deja el email en el despachador y vuelve; un fallo de envío se registra ahí."""
        await self._canal.enviar(destinatario, asunto, cuerpo)
