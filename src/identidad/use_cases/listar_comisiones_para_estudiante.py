"""Caso de uso: qué cursa un estudiante y en qué comisiones se puede anotar (`US-13.2.2`)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.identidad.entities.ports.comisiones_abiertas_port import (
    ComisionAbierta,
    ComisionesAbiertasPort,
)
from src.identidad.entities.ports.cursadas_anteriores_port import (
    CursadaAnterior,
    CursadasAnterioresPort,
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
class CursadaAnteriorParaEstudiante:
    """Una cursada anterior con su materia resuelta (`US-13.2.3`)."""

    id: UUID
    materia_id: UUID
    materia: str
    horario: str
    docentes: tuple[str, ...]
    motivo: str
    fecha: datetime | None


@dataclass(frozen=True)
class ComisionesParaEstudiante:
    """Lo que cursa, lo que se le ofrece y lo que cursó."""

    cursando: list[ComisionParaEstudiante]
    abiertas: list[ComisionParaEstudiante]
    anteriores: list[CursadaAnteriorParaEstudiante]


class ListarComisionesParaEstudianteUseCase:
    """Separa las comisiones abiertas entre las que cursa y las que se le pueden ofrecer."""

    def __init__(
        self,
        abiertas: ComisionesAbiertasPort,
        anteriores: CursadasAnterioresPort,
        materias: MateriaPort,
    ) -> None:
        """Recibe las lecturas de comisiones abiertas y anteriores, y el puerto de materias."""
        self._abiertas = abiertas
        self._anteriores = anteriores
        self._materias = materias

    async def execute(self, estudiante_id: UUID) -> ComisionesParaEstudiante:
        """Devuelve las tres listas; cursando y abiertas, por nombre de materia y horario.

        Solo se ofrecen comisiones con docente y de una materia activa; lo que ya cursa se
        muestra siempre.
        """
        comisiones = await self._abiertas.listar(estudiante_id)
        anteriores = await self._anteriores.listar(estudiante_id)
        materias = await self._materias_de(
            {c.materia_id for c in comisiones} | {c.materia_id for c in anteriores}
        )
        cursando, abiertas = _separar(comisiones, materias)
        return ComisionesParaEstudiante(cursando, abiertas, _resolver(anteriores, materias))

    async def _materias_de(self, ids: set[UUID]) -> dict[UUID, MateriaDTO]:
        """Las materias de esas comisiones, por id; cada una se consulta una vez."""
        materias: dict[UUID, MateriaDTO] = {}
        for materia_id in ids:
            materia = await self._materias.obtener(materia_id)
            if materia is not None:
                materias[materia_id] = materia
        return materias


def _separar(
    comisiones: list[ComisionAbierta], materias: dict[UUID, MateriaDTO]
) -> tuple[list[ComisionParaEstudiante], list[ComisionParaEstudiante]]:
    """Lo que cursa y lo que se le ofrece, cada lista ordenada."""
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
    return sorted(cursando, key=_orden), sorted(abiertas, key=_orden)


def _resolver(
    anteriores: list[CursadaAnterior], materias: dict[UUID, MateriaDTO]
) -> list[CursadaAnteriorParaEstudiante]:
    """Las cursadas anteriores con su materia; se omiten las de una materia inexistente."""
    return [
        _vista_anterior(c, materias[c.materia_id].nombre)
        for c in anteriores
        if c.materia_id in materias
    ]


def _vista(comision: ComisionAbierta, materia: str, cursadas: set[UUID]) -> ComisionParaEstudiante:
    return ComisionParaEstudiante(
        id=comision.id,
        materia_id=comision.materia_id,
        materia=materia,
        horario=comision.horario,
        docentes=comision.docentes,
        ya_cursa_la_materia=comision.materia_id in cursadas,
    )


def _vista_anterior(cursada: CursadaAnterior, materia: str) -> CursadaAnteriorParaEstudiante:
    return CursadaAnteriorParaEstudiante(
        id=cursada.id,
        materia_id=cursada.materia_id,
        materia=materia,
        horario=cursada.horario,
        docentes=cursada.docentes,
        motivo=cursada.motivo.value,
        fecha=cursada.fecha,
    )


def _orden(vista: ComisionParaEstudiante) -> tuple[str, str]:
    return (vista.materia.casefold(), vista.horario.casefold())
