"""Dobles en memoria de los puertos de Notificaciones."""

from __future__ import annotations

from uuid import UUID, uuid4

from src.notificaciones.entities.ports.canal_envio_port import CanalEnvioPort
from src.notificaciones.entities.ports.comision_consulta_port import (
    ComisionConsultaPort,
    DestinatarioNotificacion,
)


class FakeComisionConsultaPort(ComisionConsultaPort):
    """Devuelve lo que se le precarga; puede fallar en cada una de sus dos consultas."""

    def __init__(self) -> None:
        self.comisiones_por_materia: dict = {}
        self.destinatarios_por_comisiones: dict = {}
        self.falla_comisiones = False
        self.falla_destinatarios = False
        self.consultas_de_destinatarios = 0

    async def listar_comisiones_por_materia(self, materia_id):
        if self.falla_comisiones:
            raise ConnectionError("base no disponible")
        return self.comisiones_por_materia.get(materia_id, [])

    async def listar_destinatarios(self, comision_ids):
        self.consultas_de_destinatarios += 1
        if self.falla_destinatarios:
            raise ConnectionError("base no disponible")
        clave = tuple(sorted(comision_ids, key=str))
        return self.destinatarios_por_comisiones.get(clave, [])


class FakeCanalEnvioPort(CanalEnvioPort):
    """Registra cada envío; puede fallar para destinatarios elegidos."""

    def __init__(self) -> None:
        self.enviados: list[tuple[str, str, str]] = []
        self.materias: list[UUID | None] = []
        self.falla_para: set[str] = set()

    async def enviar(self, destinatario_email, asunto, cuerpo, materia_id=None) -> None:
        if destinatario_email in self.falla_para:
            raise ConnectionError("SMTP no disponible")
        self.enviados.append((destinatario_email, asunto, cuerpo))
        self.materias.append(materia_id)


def destinatario(nombre: str, email: str) -> DestinatarioNotificacion:
    return DestinatarioNotificacion(estudiante_id=uuid4(), nombre=nombre, email=email)
