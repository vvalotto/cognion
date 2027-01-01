"""Dobles en memoria de los puertos de Trabajos prácticos."""

from __future__ import annotations

from collections.abc import Collection
from copy import deepcopy
from datetime import UTC, datetime
from uuid import UUID, uuid4

from src.shared.entities.ports.reloj import Reloj
from src.trabajos_practicos.entities.errors import ComisionConTrabajo, YaTieneGrupo
from src.trabajos_practicos.entities.evaluacion_de_entrega import (
    EvaluacionDeEntrega,
)
from src.trabajos_practicos.entities.evaluacion_final import EvaluacionFinal, RenglonFinal
from src.trabajos_practicos.entities.grupo import Grupo, Renglon
from src.trabajos_practicos.entities.historial_de_evaluacion import (
    RenglonDeEvaluacion,
)
from src.trabajos_practicos.entities.participantes import Participantes
from src.trabajos_practicos.entities.ports.comisiones_port import ComisionesPort, DatosDeComision
from src.trabajos_practicos.entities.ports.evaluacion_repository_port import (
    EvaluacionRepositoryPort,
)
from src.trabajos_practicos.entities.ports.final_repository_port import (
    FinalRepositoryPort,
    GrupoConFinalCerrada,
)
from src.trabajos_practicos.entities.ports.grupo_repository_port import (
    GrupoRepositoryPort,
    LugarDelGrupo,
)
from src.trabajos_practicos.entities.ports.materias_port import MateriasPort
from src.trabajos_practicos.entities.ports.participantes_port import ParticipantesPort
from src.trabajos_practicos.entities.ports.todas_las_evaluaciones_port import (
    TodasLasEvaluacionesPort,
)
from src.trabajos_practicos.entities.ports.trabajo_practico_repository_port import (
    TrabajoPracticoRepositoryPort,
)
from src.trabajos_practicos.entities.trabajo_practico import TrabajoPractico

AHORA = datetime(2027, 3, 8, 10, tzinfo=UTC)


class RelojFijo(Reloj):
    """Siempre la misma hora."""

    def ahora(self) -> datetime:
        return AHORA


class FakeTrabajos(TrabajoPracticoRepositoryPort):
    """Guarda copias: un cambio que no se guarda no se ve."""

    def __init__(self) -> None:
        self.trabajos: dict[UUID, TrabajoPractico] = {}
        self.bloqueados: list[UUID] = []
        self.compartidos: list[UUID] = []

    async def guardar(self, trabajo: TrabajoPractico) -> None:
        comisiones = {a.comision_id for a in trabajo.aplicaciones}
        for otro in self.trabajos.values():
            if otro.id != trabajo.id and comisiones & {a.comision_id for a in otro.aplicaciones}:
                raise ComisionConTrabajo()
        self.trabajos[trabajo.id] = deepcopy(trabajo)

    async def obtener(self, trabajo_id: UUID) -> TrabajoPractico | None:
        return deepcopy(self.trabajos.get(trabajo_id))

    async def obtener_para_modificar(
        self, trabajo_id: UUID, *, compartido: bool = False
    ) -> TrabajoPractico | None:
        (self.compartidos if compartido else self.bloqueados).append(trabajo_id)
        return await self.obtener(trabajo_id)

    async def obtener_de_la_comision(self, comision_id: UUID) -> TrabajoPractico | None:
        for trabajo in self.trabajos.values():
            if any(a.comision_id == comision_id for a in trabajo.aplicaciones):
                return deepcopy(trabajo)
        return None

    async def listar_de_la_materia(self, materia_id: UUID) -> list[TrabajoPractico]:
        return [deepcopy(t) for t in self.trabajos.values() if t.materia_id == materia_id]


class FakeComisiones(ComisionesPort):
    """Comisiones y docentes asignados."""

    def __init__(self) -> None:
        self.comisiones: dict[UUID, DatosDeComision] = {}
        self.asignados: set[tuple[UUID, UUID]] = set()

    def agregar(self, materia_id: UUID, docente_id: UUID | None, *, abierta: bool = True) -> UUID:
        comision_id = uuid4()
        horario = f"Comisión {len(self.comisiones) + 1}"
        self.comisiones[comision_id] = DatosDeComision(comision_id, materia_id, horario, abierta)
        if docente_id is not None:
            self.asignados.add((docente_id, comision_id))
        return comision_id

    def cerrar(self, comision_id: UUID) -> None:
        antes = self.comisiones[comision_id]
        self.comisiones[comision_id] = DatosDeComision(
            antes.id, antes.materia_id, antes.horario, False
        )

    async def obtener(self, comision_id: UUID) -> DatosDeComision | None:
        return self.comisiones.get(comision_id)

    async def es_docente_de_la_comision(self, docente_id: UUID, comision_id: UUID) -> bool:
        return (docente_id, comision_id) in self.asignados

    async def es_docente_de_la_materia(self, docente_id: UUID, materia_id: UUID) -> bool:
        return any(
            d == docente_id and self.comisiones[c].materia_id == materia_id
            for d, c in self.asignados
        )


class FakeMaterias(MateriasPort):
    """Nombres de materias."""

    def __init__(self, nombres: dict[UUID, str] | None = None) -> None:
        self.nombres = nombres or {}

    async def nombre_de(self, materia_id: UUID) -> str | None:
        return self.nombres.get(materia_id)


class FakeGrupos(GrupoRepositoryPort):
    """Guarda copias y junta el historial aparte; nadie figura en dos grupos de la comisión."""

    def __init__(self) -> None:
        self.grupos: dict[UUID, Grupo] = {}
        self.historial: list[tuple[UUID, Renglon]] = []
        self.evaluaciones_confirmadas = False

    async def guardar(self, grupo: Grupo) -> None:
        for otro in self.grupos.values():
            misma = otro.comision_id == grupo.comision_id and otro.id != grupo.id
            if misma and otro.integrantes & grupo.integrantes:
                raise YaTieneGrupo()
        self.historial += [(grupo.id, renglon) for renglon in grupo.renglones]
        grupo.renglones.clear()
        self.grupos[grupo.id] = deepcopy(grupo)

    async def lugar_de(self, grupo_id: UUID) -> LugarDelGrupo | None:
        grupo = self.grupos.get(grupo_id)
        return None if grupo is None else LugarDelGrupo(grupo.trabajo_id, grupo.comision_id)

    async def listar(self, lugar: LugarDelGrupo) -> list[Grupo]:
        return [
            deepcopy(g)
            for g in self.grupos.values()
            if LugarDelGrupo(g.trabajo_id, g.comision_id) == lugar
        ]

    async def hay_evaluaciones_confirmadas(self, lugar: LugarDelGrupo) -> bool:
        return self.evaluaciones_confirmadas


class FakeEvaluaciones(EvaluacionRepositoryPort, TodasLasEvaluacionesPort):
    """Guarda copias y junta el historial aparte."""

    def __init__(self) -> None:
        self.evaluaciones: dict[tuple[UUID, UUID], EvaluacionDeEntrega] = {}
        self.renglones: dict[tuple[UUID, UUID], list[RenglonDeEvaluacion]] = {}
        self.bloqueadas: list[tuple[UUID, UUID]] = []

    async def obtener(self, grupo_id: UUID, entrega_id: UUID) -> EvaluacionDeEntrega:
        vacia = EvaluacionDeEntrega(grupo_id, entrega_id)
        return deepcopy(self.evaluaciones.get((grupo_id, entrega_id), vacia))

    async def obtener_para_modificar(self, grupo_id: UUID, entrega_id: UUID) -> EvaluacionDeEntrega:
        self.bloqueadas.append((grupo_id, entrega_id))
        return await self.obtener(grupo_id, entrega_id)

    async def listar(self, grupos: list[UUID], entrega_id: UUID) -> dict[UUID, EvaluacionDeEntrega]:
        return {
            g: deepcopy(evaluacion)
            for (g, e), evaluacion in self.evaluaciones.items()
            if g in grupos and e == entrega_id
        }

    async def de_los_grupos(self, grupos: Collection[UUID]) -> list[EvaluacionDeEntrega]:
        return [deepcopy(e) for (g, _), e in self.evaluaciones.items() if g in grupos]

    async def historial(self, grupo_id: UUID, entrega_id: UUID) -> list[RenglonDeEvaluacion]:
        return list(self.renglones.get((grupo_id, entrega_id), []))

    async def guardar(self, evaluacion: EvaluacionDeEntrega) -> None:
        clave = evaluacion.grupo_id, evaluacion.entrega_id
        self.renglones.setdefault(clave, []).extend(evaluacion.renglones)
        evaluacion.renglones.clear()
        self.evaluaciones[clave] = deepcopy(evaluacion)


class FakeFinales(FinalRepositoryPort):
    """Guarda copias y junta el historial aparte."""

    def __init__(self, grupos: FakeGrupos) -> None:
        self._grupos = grupos
        self.finales: dict[UUID, EvaluacionFinal] = {}
        self.renglones: dict[UUID, list[RenglonFinal]] = {}
        self.bloqueadas: list[UUID] = []

    async def listar(self, grupos: Collection[UUID]) -> dict[UUID, EvaluacionFinal]:
        return {g: deepcopy(self.finales.get(g, EvaluacionFinal(g))) for g in grupos}

    async def obtener_para_modificar(self, grupo_id: UUID) -> EvaluacionFinal:
        self.bloqueadas.append(grupo_id)
        return (await self.listar([grupo_id]))[grupo_id]

    async def cerradas(self, trabajo_id: UUID) -> list[GrupoConFinalCerrada]:
        return [
            GrupoConFinalCerrada(g.id, g.numero, g.comision_id)
            for g in self._grupos.grupos.values()
            if g.trabajo_id == trabajo_id and g.id in self.finales and self.finales[g.id].cerrada
        ]

    async def historial(self, grupo_id: UUID) -> list[RenglonFinal]:
        return list(self.renglones.get(grupo_id, []))

    async def guardar(self, final: EvaluacionFinal) -> None:
        self.renglones.setdefault(final.grupo_id, []).extend(final.renglones)
        final.renglones.clear()
        self.finales[final.grupo_id] = deepcopy(final)


class FakeParticipantes(ParticipantesPort):
    """Los participantes de cada comisión."""

    def __init__(self) -> None:
        self.por_comision: dict[UUID, Participantes] = {}
        self.ya_no_estan: dict[UUID, str] = {}

    async def de_la_comision(self, comision_id: UUID) -> Participantes:
        return self.por_comision.get(comision_id, Participantes({}, {}))

    async def nombres(self, cuentas: Collection[UUID]) -> dict[UUID, str]:
        todos = dict(self.ya_no_estan)
        for participantes in self.por_comision.values():
            todos |= participantes.estudiantes | participantes.docentes
        return {cuenta: todos[cuenta] for cuenta in cuentas if cuenta in todos}
