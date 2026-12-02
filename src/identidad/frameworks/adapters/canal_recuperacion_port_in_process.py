"""Adaptador de `CanalRecuperacionPort` — llamada in-process a BC Notificaciones (`US-ADJ-38`).

Usa solo la interfaz pública de Notificaciones (`ADR-033`, `US-12.4.3`), que recibe ya armada.
El destinatario ya lo tiene Identidad, y el texto del email de recuperación es de Identidad:
Notificaciones solo lo envía.
"""

from __future__ import annotations

from src.identidad.entities.ports.canal_recuperacion_port import CanalRecuperacionPort
from src.notificaciones.publico import EmailsDeNotificaciones
from src.settings import settings


class CanalRecuperacionPortInProcess(CanalRecuperacionPort):
    """Implementa `CanalRecuperacionPort` sobre la interfaz pública de Notificaciones."""

    def __init__(self, emails: EmailsDeNotificaciones) -> None:
        """Recibe la interfaz de envío de emails de Notificaciones."""
        self._emails = emails

    async def enviar_recuperacion(self, email_destinatario: str, token: str) -> None:
        """Compone y envía el email de recuperación.

        No captura excepciones (ver `CanalRecuperacionPort.enviar_recuperacion`) — el manejo
        de un fallo de envío es responsabilidad del Use Case que invoca este puerto.
        """
        link = f"{settings.frontend_url}/recuperar-password/{token}"
        asunto = "Recuperar tu contraseña"
        cuerpo = (
            "Recibimos una solicitud para recuperar el acceso a tu cuenta.\n\n"
            f"Ingresá a este link para definir una contraseña nueva: {link}\n\n"
            "Este link vence en 1 hora. Si no solicitaste este cambio, podés ignorar este "
            "email."
        )
        await self._emails.enviar(email_destinatario, asunto, cuerpo)


def crear_canal_de_recuperacion() -> CanalRecuperacionPortInProcess:
    """Arma el adaptador con la interfaz de Notificaciones."""
    return CanalRecuperacionPortInProcess(EmailsDeNotificaciones())
