"""Los grupos de una comisión en conjunto: las reglas que un grupo solo no puede comprobar."""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass
from uuid import UUID, uuid4

from src.trabajos_practicos.entities.errors import (
    EvaluacionEmpezada,
    GrupoNoExiste,
    NoIntegraElGrupo,
    UnicoIntegrante,
    YaTieneGrupo,
)
from src.trabajos_practicos.entities.grupo import Asignacion, Firma, Grupo, Hecho
from src.trabajos_practicos.entities.participantes import Participantes
from src.trabajos_practicos.entities.trabajo_practico import TrabajoPractico


@dataclass
class GruposDeLaComision:
    """Los grupos de un trabajo práctico en una comisión, abiertos por un docente (`firma`).

    Los métodos que modifican devuelven los grupos que cambiaron. `evaluacion_empezada` dice si ya
    hay una evaluación confirmada en la comisión.
    """

    trabajo: TrabajoPractico
    comision_id: UUID
    participantes: Participantes
    grupos: list[Grupo]
    firma: Firma
    evaluacion_empezada: bool = False

    def grupo(self, grupo_id: UUID) -> Grupo:
        """El grupo con ese id; levanta `GrupoNoExiste` si no es de esta comisión."""
        for grupo in self.grupos:
            if grupo.id == grupo_id:
                return grupo
        raise GrupoNoExiste(grupo_id)

    def ids(self) -> list[UUID]:
        """Los de todos los grupos."""
        return [grupo.id for grupo in self.grupos]

    def sin_grupo(self) -> set[UUID]:
        """Los inscriptos que no figuran en ningún grupo."""
        return self.participantes.estudiantes.keys() - self._con_grupo()

    def evaluadores(self, grupo: Grupo, entrega_id: UUID) -> set[UUID]:
        """Los docentes asignados al grupo en esa entrega que siguen en la comisión."""
        return grupo.docentes_de(entrega_id) & self.participantes.docentes.keys()

    def armar(self, estudiantes: Collection[UUID]) -> Grupo:
        """Arma el grupo con el número siguiente."""
        self._exigir_libres(estudiantes)
        numero = max((grupo.numero for grupo in self.grupos), default=0) + 1
        grupo = Grupo(uuid4(), self.trabajo.id, self.comision_id, numero)
        grupo.cambiar_integrantes(Hecho.GRUPO_ARMADO, estudiantes, self.firma)
        self.grupos.append(grupo)
        return grupo

    def sumar(self, grupo_id: UUID, estudiantes: Collection[UUID]) -> Grupo:
        """Suma estudiantes sin grupo a uno ya armado."""
        grupo = self.grupo(grupo_id)
        self._exigir_libres(estudiantes)
        todos = grupo.integrantes | set(estudiantes)
        grupo.cambiar_integrantes(Hecho.ESTUDIANTES_SUMADOS, todos, self.firma)
        return grupo

    def cambiar_de_grupo(
        self, origen_id: UUID, destino_id: UUID, estudiante_id: UUID
    ) -> tuple[Grupo, Grupo]:
        """Pasa a un integrante a otro grupo; devuelve el que deja y el que lo recibe."""
        origen, destino = self.grupo(origen_id), self.grupo(destino_id)
        activos = origen.integrantes & self.participantes.estudiantes.keys()
        if estudiante_id not in activos or origen is destino:
            raise NoIntegraElGrupo()
        if len(activos) == 1:
            raise UnicoIntegrante()
        hecho, quien = Hecho.ESTUDIANTE_CAMBIADO, {estudiante_id}
        origen.cambiar_integrantes(hecho, origen.integrantes - quien, self.firma)
        destino.cambiar_integrantes(hecho, destino.integrantes | quien, self.firma)
        return origen, destino

    def asignar(self, grupo_id: UUID, asignacion: Asignacion) -> Grupo:
        """Dice quiénes evalúan al grupo, o solo una entrega que siga vigente."""
        grupo = self.grupo(grupo_id)
        if asignacion.entrega_id is not None:
            self.trabajo.exigir_vigente(asignacion.entrega_id, self.comision_id)
        asignacion.exigir_que_sean_de(self.participantes.docentes)
        grupo.asignar(asignacion, self.firma)
        return grupo

    def quitar_cambio(self, grupo_id: UUID, entrega_id: UUID) -> Grupo:
        """La entrega vuelve a los docentes del grupo; si no tenía un cambio, queda igual."""
        grupo = self.grupo(grupo_id)
        grupo.asignar(Asignacion(frozenset(), entrega_id), self.firma)
        return grupo

    def _con_grupo(self) -> set[UUID]:
        """Todos los que figuran en algún grupo."""
        return {estudiante for grupo in self.grupos for estudiante in grupo.integrantes}

    def _exigir_libres(self, estudiantes: Collection[UUID]) -> None:
        """Hay estudiantes, todos inscriptos y sin grupo, y nadie confirmó una evaluación."""
        if self.evaluacion_empezada:
            raise EvaluacionEmpezada()
        self.participantes.exigir_inscriptos(estudiantes)
        repetidos = self._con_grupo() & set(estudiantes)
        if repetidos:
            raise YaTieneGrupo(self.participantes.nombres_de(repetidos))
