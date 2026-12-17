"""Caso de uso: qué cursa un estudiante y en qué comisiones se puede anotar (`US-13.2.2`)."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from src.identidad.entities.ports.comisiones_abiertas_port import (
    ComisionAbierta,
    ComisionesAbiertasPort,
)
from src.identidad.entities.ports.materia_port import MateriaDTO, MateriaPort


@dataclass(frozen=True)
class ComisionParaEstudiante:
    """Una comisión abierta con su materia resuelta."""

    id: UUID
    materia_id: UUID
    materia: str
    horario: str
    docentes: tuple[str, ...]
    ya_cursa_la_materia: bool


@dataclass(frozen=True)
class ComisionesParaEstudiante:
    """Lo que cursa y lo que se le ofrece."""

    cursando: list[ComisionParaEstudiante]
    abiertas: list[ComisionParaEstudiante]


class ListarComisionesParaEstudianteUseCase:
    """Separa las comisiones abiertas entre las que cursa y las que se le pueden ofrecer."""

    def __init__(self, abiertas: ComisionesAbiertasPort, materias: MateriaPort) -> None:
        """Recibe la lectura de comisiones abiertas y el puerto de materias."""
        self._abiertas = abiertas
        self._materias = materias

    async def execute(self, estudiante_id: UUID) -> ComisionesParaEstudiante:
        """Devuelve ambas listas, ordenadas por nombre de materia y horario.

        Solo se ofrecen comisiones con docente y de una materia activa; lo que ya cursa se
        muestra siempre.
        """
        comisiones = await self._abiertas.listar(estudiante_id)
        materias = await self._materias_de(comisiones)
        cursadas = {c.materia_id for c in comisiones if c.inscripto}
        cursando: list[ComisionParaEstudiante] = []
        abiertas: list[ComisionParaEstudiante] = []
        for comision in comisiones:
            materia = materias.get(comision.materia_id)
            if materia is None:
                continue
            vista = _vista(comision, materia.nombre, cursadas)
            if comision.inscripto:
                cursando.append(vista)
            elif comision.docentes and materia.activa:
                abiertas.append(vista)
        return ComisionesParaEstudiante(sorted(cursando, key=_orden), sorted(abiertas, key=_orden))

    async def _materias_de(self, comisiones: list[ComisionAbierta]) -> dict[UUID, MateriaDTO]:
        """Las materias de esas comisiones, por id; cada una se consulta una vez."""
        materias: dict[UUID, MateriaDTO] = {}
        for materia_id in {c.materia_id for c in comisiones}:
            materia = await self._materias.obtener(materia_id)
            if materia is not None:
                materias[materia_id] = materia
        return materias


def _vista(comision: ComisionAbierta, materia: str, cursadas: set[UUID]) -> ComisionParaEstudiante:
    return ComisionParaEstudiante(
        id=comision.id,
        materia_id=comision.materia_id,
        materia=materia,
        horario=comision.horario,
        docentes=comision.docentes,
        ya_cursa_la_materia=comision.materia_id in cursadas,
    )


def _orden(vista: ComisionParaEstudiante) -> tuple[str, str]:
    return (vista.materia.casefold(), vista.horario.casefold())
