"""Casos de uso del estudiante: sus trabajos prácticos y sus notas (`RF-34`)."""

from __future__ import annotations

from uuid import UUID

from src.trabajos_practicos.entities.entregas_de_la_comision import EntregasDeLaComision
from src.trabajos_practicos.entities.errors import TrabajoPracticoNoExiste
from src.trabajos_practicos.entities.grupo import Grupo
from src.trabajos_practicos.entities.notas_del_estudiante import (
    MiGrupo,
    NotasDelEstudiante,
    TrabajoEnComision,
)
from src.trabajos_practicos.entities.ports.final_repository_port import FinalRepositoryPort
from src.trabajos_practicos.entities.ports.grupo_repository_port import (
    GrupoRepositoryPort,
    LugarDelGrupo,
)
from src.trabajos_practicos.entities.ports.inscripciones_port import InscripcionesPort
from src.trabajos_practicos.entities.ports.participantes_port import ParticipantesPort
from src.trabajos_practicos.entities.ports.todas_las_evaluaciones_port import (
    TodasLasEvaluacionesPort,
)
from src.trabajos_practicos.entities.ports.trabajo_practico_repository_port import (
    TrabajoPracticoRepositoryPort,
)


class ListarMisTrabajosUseCase:
    """Los trabajos de las comisiones donde el estudiante tiene la inscripción activa."""

    def __init__(
        self, inscripciones: InscripcionesPort, trabajos: TrabajoPracticoRepositoryPort
    ) -> None:
        """Recibe la consulta de inscripciones y los trabajos."""
        self._inscripciones = inscripciones
        self._trabajos = trabajos

    async def execute(self, estudiante_id: UUID) -> list[TrabajoEnComision]:
        """Uno por trabajo: si lo cursa en dos comisiones, vale la que sigue abierta."""
        encontrados: dict[UUID, TrabajoEnComision] = {}
        for comision_id in await self._inscripciones.comisiones_de(estudiante_id):
            trabajo = await self._trabajos.obtener_de_la_comision(comision_id)
            if trabajo is not None:
                encontrados.setdefault(trabajo.id, TrabajoEnComision(trabajo, comision_id))
        return list(encontrados.values())


class GrupoDelEstudianteService:
    """Busca el grupo donde está hoy un estudiante."""

    def __init__(self, participantes: ParticipantesPort, finales: FinalRepositoryPort) -> None:
        """Recibe la consulta de participantes y las evaluaciones finales."""
        self._participantes = participantes
        self._finales = finales

    async def buscar(
        self, estudiante_id: UUID, comision_id: UUID, grupos: list[Grupo]
    ) -> MiGrupo | None:
        """Su grupo, o `None` si no tiene."""
        grupo = next((g for g in grupos if estudiante_id in g.integrantes), None)
        if grupo is None:
            return None
        estudiantes = (await self._participantes.de_la_comision(comision_id)).estudiantes
        return MiGrupo(
            grupo,
            {e: nombre for e, nombre in estudiantes.items() if e in grupo.integrantes},
            (await self._finales.listar([grupo.id]))[grupo.id],
        )


class VerMiTrabajoUseCase:
    """Un trabajo práctico con las notas de un estudiante."""

    def __init__(
        self,
        listar: ListarMisTrabajosUseCase,
        grupos: GrupoRepositoryPort,
        evaluaciones: TodasLasEvaluacionesPort,
        buscar: GrupoDelEstudianteService,
    ) -> None:
        """Recibe el listado, los grupos, lo evaluado y el servicio que busca su grupo."""
        self._listar = listar
        self._grupos = grupos
        self._evaluaciones = evaluaciones
        self._buscar = buscar

    async def execute(self, estudiante_id: UUID, trabajo_id: UUID) -> NotasDelEstudiante:
        """Sus notas; uno que no cursa se trata como inexistente, para no revelar que existe."""
        for cursado in await self._listar.execute(estudiante_id):
            if cursado.trabajo.id == trabajo_id:
                return await self._reunir(estudiante_id, cursado)
        raise TrabajoPracticoNoExiste(trabajo_id)

    async def _reunir(self, estudiante_id: UUID, cursado: TrabajoEnComision) -> NotasDelEstudiante:
        """Busca lo evaluado en toda la comisión: puede tener notas de un grupo anterior."""
        trabajo, comision_id = cursado.trabajo, cursado.comision_id
        grupos = await self._grupos.listar(LugarDelGrupo(trabajo.id, comision_id))
        evaluaciones = await self._evaluaciones.de_los_grupos([grupo.id for grupo in grupos])
        return NotasDelEstudiante(
            estudiante_id,
            cursado,
            EntregasDeLaComision(trabajo.vigentes_en(comision_id), evaluaciones),
            await self._buscar.buscar(estudiante_id, comision_id, grupos),
        )
