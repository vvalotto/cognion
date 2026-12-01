"""El adaptador de materias traduce lo que dice la interfaz pública de Banco (`US-12.4.1`)."""

from uuid import uuid4

from src.actividad_evaluativa.entities.ports.materia_consulta_port import MateriaDTO
from src.actividad_evaluativa.frameworks.adapters.materia_consulta_port_in_process import (
    MateriaConsultaPortInProcess,
)
from src.banco_preguntas.publico import MateriaPublicada

MATERIA = MateriaPublicada(uuid4(), "Ingeniería de Software")


class _Banco:
    async def obtener(self, materia_id):
        return MATERIA if materia_id == MATERIA.id else None


async def test_entrega_la_materia_con_su_nombre() -> None:
    """Pasa al tipo del puerto de este contexto."""
    adaptador = MateriaConsultaPortInProcess(_Banco())

    assert await adaptador.obtener(MATERIA.id) == MateriaDTO(id=MATERIA.id, nombre=MATERIA.nombre)


async def test_una_materia_que_no_existe_es_none() -> None:
    """Sin error."""
    assert await MateriaConsultaPortInProcess(_Banco()).obtener(uuid4()) is None
