"""Tests unitarios de `NotificacionPortInProcess` (US-5.1.2, US-5.1.3, US-12.4.3).

El adaptador recibe la interfaz pública de Notificaciones (`ADR-033`); acá se le da un doble en
memoria, sin base ni atributos privados.
"""

from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

from src.actividad_evaluativa.frameworks.adapters.notificacion_port_in_process import (
    NotificacionPortInProcess,
)


class _FakeAvisos:
    """Doble de `AvisosDeNotificaciones`: registra cada llamada."""

    def __init__(self) -> None:
        self.aperturas: list[tuple] = []
        self.cierres: list[tuple] = []

    async def avisar_apertura(self, *args):
        self.aperturas.append(args)

    async def avisar_cierre(self, *args):
        self.cierres.append(args)


def _construir_adapter() -> tuple[NotificacionPortInProcess, _FakeAvisos]:
    fake = _FakeAvisos()
    avisos: Any = fake
    return NotificacionPortInProcess(avisos), fake


class TestNotificacionPortInProcess:
    async def test_notificar_apertura_delega_en_los_avisos_de_notificaciones(self):
        adapter, fake = _construir_adapter()
        actividad_id, materia_id = uuid4(), uuid4()
        apertura = datetime.now(UTC)
        cierre = apertura + timedelta(days=7)
        comisiones_ids = [uuid4()]

        await adapter.notificar_apertura(
            actividad_id,
            materia_id,
            "Ingeniería de Software",
            "Parcial 1",
            apertura,
            cierre,
            comisiones_ids,
        )

        assert fake.aperturas == [
            (
                actividad_id,
                materia_id,
                "Ingeniería de Software",
                "Parcial 1",
                apertura,
                cierre,
                comisiones_ids,
            )
        ]
        assert fake.cierres == []

    async def test_notificar_cierre_delega_en_los_avisos_de_notificaciones(self):
        adapter, fake = _construir_adapter()
        actividad_id, materia_id = uuid4(), uuid4()
        comisiones_ids = [uuid4(), uuid4()]

        await adapter.notificar_cierre(
            actividad_id, materia_id, "Gestión de Proyectos", "Parcial 2", comisiones_ids
        )

        assert fake.cierres == [
            (actividad_id, materia_id, "Gestión de Proyectos", "Parcial 2", comisiones_ids)
        ]
        assert fake.aperturas == []
