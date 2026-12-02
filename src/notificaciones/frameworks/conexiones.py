"""Lo que Notificaciones necesita de otros contextos y se conecta al armar la aplicación (`US-12.4.3`)."""

from __future__ import annotations

from src.notificaciones.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.shared.frameworks.conexiones import Conexion

COMISIONES: Conexion[ComisionConsultaPort] = Conexion(
    "comisiones y destinatarios de Notificaciones (`ComisionConsultaPort`, de Identidad)"
)
