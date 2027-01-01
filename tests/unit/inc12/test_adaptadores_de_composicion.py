"""Los adaptadores de la composición traducen la interfaz del proveedor al puerto del consumidor
(`US-12.4.3`, `ADR-033`).
"""

from __future__ import annotations

from typing import Any
from uuid import UUID, uuid4

from src.banco_preguntas.publico import MateriaPublicada
from src.composicion.adaptadores import (
    ComisionesDesdeIdentidad,
    EvaluacionesDesdeActividad,
    MateriasDesdeBanco,
    UsoDeMateriaDesdeTrabajos,
    UsoDesdeTrabajos,
)
from src.identidad.entities.ports.materia_port import MateriaDTO
from src.identidad.publico import ComisionPublicada, DestinatarioPublicado
from src.notificaciones.entities.ports.comision_consulta_port import DestinatarioNotificacion


class _MateriasFalsas:
    def __init__(self, materias: list[MateriaPublicada]) -> None:
        self._materias = {m.id: m for m in materias}

    async def obtener(self, materia_id: UUID) -> MateriaPublicada | None:
        return self._materias.get(materia_id)


class _EvaluacionesFalsas:
    def __init__(self, con_evaluaciones: set[UUID]) -> None:
        self._ids = con_evaluaciones

    async def estudiante_tiene_evaluaciones(self, estudiante_id: UUID) -> bool:
        return estudiante_id in self._ids


class _ComisionesFalsas:
    def __init__(
        self,
        por_materia: dict[UUID, list[ComisionPublicada]],
        destinatarios: dict[UUID, list[DestinatarioPublicado]],
    ) -> None:
        self._por_materia = por_materia
        self._destinatarios = destinatarios

    async def de_la_materia(self, materia_id: UUID) -> list[ComisionPublicada]:
        return self._por_materia.get(materia_id, [])

    async def destinatarios_de(self, comision_id: UUID) -> list[DestinatarioPublicado]:
        return self._destinatarios.get(comision_id, [])


class _UsoFalso:
    def __init__(self, usados: set[UUID]) -> None:
        self._usados = usados

    async def comision_tiene_trabajo(self, comision_id: UUID) -> bool:
        return comision_id in self._usados

    async def materia_tiene_trabajos(self, materia_id: UUID) -> bool:
        return materia_id in self._usados

    async def cuenta_figura(self, usuario_id: UUID) -> bool:
        return usuario_id in self._usados


class TestUsoDesdeTrabajos:
    async def test_dice_si_la_comision_o_la_materia_tienen_trabajo(self):
        usada = uuid4()
        falso: Any = _UsoFalso({usada})

        assert await UsoDesdeTrabajos(falso).tiene_trabajo_practico(usada)
        assert not await UsoDesdeTrabajos(falso).tiene_trabajo_practico(uuid4())
        assert await UsoDesdeTrabajos(falso).cuenta_figura(usada)
        assert not await UsoDesdeTrabajos(falso).cuenta_figura(uuid4())
        assert await UsoDeMateriaDesdeTrabajos(falso).tiene_trabajos_practicos(usada)
        assert not await UsoDeMateriaDesdeTrabajos(falso).tiene_trabajos_practicos(uuid4())


class TestMateriasDesdeBanco:
    async def test_traduce_a_los_tipos_de_identidad(self):
        materia = MateriaPublicada(uuid4(), "Ingeniería de Software")
        falsas: Any = _MateriasFalsas([materia])
        adaptador = MateriasDesdeBanco(falsas)

        assert await adaptador.obtener(materia.id) == MateriaDTO(materia.id, materia.nombre)

    async def test_una_materia_inexistente_es_none(self):
        falsas: Any = _MateriasFalsas([])

        assert await MateriasDesdeBanco(falsas).obtener(uuid4()) is None


class TestEvaluacionesDesdeActividad:
    async def test_responde_si_el_estudiante_tiene_evaluaciones(self):
        con, sin = uuid4(), uuid4()
        falsas: Any = _EvaluacionesFalsas({con})
        adaptador = EvaluacionesDesdeActividad(falsas)

        assert await adaptador.tiene_evaluaciones(con) is True
        assert await adaptador.tiene_evaluaciones(sin) is False


class TestComisionesDesdeIdentidad:
    async def test_lista_solo_los_ids_de_las_comisiones_de_la_materia(self):
        materia, c1, c2 = uuid4(), uuid4(), uuid4()
        falsas: Any = _ComisionesFalsas(
            {materia: [ComisionPublicada(c1, "lu 10-12"), ComisionPublicada(c2, "ma 14-16")]}, {}
        )
        adaptador = ComisionesDesdeIdentidad(falsas)

        assert await adaptador.listar_comisiones_por_materia(materia) == [c1, c2]
        assert await adaptador.listar_comisiones_por_materia(uuid4()) == []

    async def test_el_roster_combinado_no_repite_estudiantes(self):
        c1, c2, ana, beto = uuid4(), uuid4(), uuid4(), uuid4()
        falsas: Any = _ComisionesFalsas(
            {},
            {
                c1: [
                    DestinatarioPublicado(ana, "Ana", "ana@x"),
                    DestinatarioPublicado(beto, "Beto", "b@x"),
                ],
                c2: [DestinatarioPublicado(ana, "Ana", "ana@x")],
            },
        )

        resultado = await ComisionesDesdeIdentidad(falsas).listar_destinatarios([c1, c2])

        assert resultado == [
            DestinatarioNotificacion(ana, "Ana", "ana@x"),
            DestinatarioNotificacion(beto, "Beto", "b@x"),
        ]

    async def test_sin_comisiones_o_sin_inscriptos_no_hay_destinatarios(self):
        falsas: Any = _ComisionesFalsas({}, {})
        adaptador = ComisionesDesdeIdentidad(falsas)

        assert await adaptador.listar_destinatarios([]) == []
        assert await adaptador.listar_destinatarios([uuid4()]) == []
