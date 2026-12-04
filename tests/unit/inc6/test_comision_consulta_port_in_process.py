"""Tests unitarios de `ComisionConsultaPortInProcess` de Actividad Evaluativa (US-6.1.1, US-12.4.2).

El adaptador recibe la interfaz pública de Identidad (`ADR-033`); acá se le da un doble en memoria,
sin base ni atributos privados.
"""

from typing import Any
from uuid import UUID, uuid4

from src.actividad_evaluativa.frameworks.adapters.comision_consulta_port_in_process import (
    ComisionConsultaPortInProcess,
)


class _FakeComisiones:
    """Doble de `ComisionesDeIdentidad` con lo que consulta el adaptador."""

    def __init__(self) -> None:
        self.materias: dict[UUID, UUID] = {}
        self.en_materia: set[tuple[UUID, UUID]] = set()
        self.en_comision: set[tuple[UUID, UUID]] = set()

    async def materia_de(self, comision_id: UUID) -> UUID | None:
        return self.materias.get(comision_id)

    async def docente_esta_en_materia(self, docente_id: UUID, materia_id: UUID) -> bool:
        return (docente_id, materia_id) in self.en_materia

    async def docente_esta_en_comision(self, docente_id: UUID, comision_id: UUID) -> bool:
        return (docente_id, comision_id) in self.en_comision


def _construir() -> tuple[ComisionConsultaPortInProcess, _FakeComisiones]:
    fake = _FakeComisiones()
    comisiones: Any = fake
    return ComisionConsultaPortInProcess(comisiones), fake


class TestObtenerMateriaId:
    async def test_devuelve_el_materia_id_de_la_comision(self):
        adapter, fake = _construir()
        comision_id, materia_id = uuid4(), uuid4()
        fake.materias[comision_id] = materia_id

        assert await adapter.obtener_materia_id(comision_id) == materia_id

    async def test_comision_inexistente_devuelve_none(self):
        adapter, _ = _construir()

        assert await adapter.obtener_materia_id(uuid4()) is None


class TestAsignacionDelDocente:
    async def test_esta_asignado_a_materia_y_a_comision_segun_la_interfaz(self):
        adapter, fake = _construir()
        docente, materia, comision = uuid4(), uuid4(), uuid4()
        fake.en_materia.add((docente, materia))
        fake.en_comision.add((docente, comision))

        assert await adapter.esta_asignado_a_materia(docente, materia) is True
        assert await adapter.esta_asignado_a_comision(docente, comision) is True
        assert await adapter.esta_asignado_a_materia(uuid4(), materia) is False
        assert await adapter.esta_asignado_a_comision(docente, uuid4()) is False
