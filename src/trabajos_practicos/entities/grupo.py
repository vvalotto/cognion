"""Agregado `Grupo`: integrantes, docentes que lo evalúan e historial (`RF-28`, `RF-29`)."""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from src.trabajos_practicos.entities.errors import DocenteAjeno, SinDocentes


class Hecho(StrEnum):
    """Qué cambió en un grupo."""

    GRUPO_ARMADO = "grupo_armado"
    ESTUDIANTES_SUMADOS = "estudiantes_sumados"
    ESTUDIANTE_CAMBIADO = "estudiante_cambiado"
    DOCENTES_CAMBIADOS = "docentes_cambiados"


@dataclass(frozen=True)
class Firma:
    """Qué docente hace un cambio, y cuándo."""

    docente_id: UUID
    en: datetime


@dataclass(frozen=True)
class Asignacion:
    """Quiénes evalúan: en todas las entregas o, con `entrega_id`, solo en esa."""

    docentes: frozenset[UUID]
    entrega_id: UUID | None = None

    @staticmethod
    def crear(docentes: Collection[UUID], entrega_id: UUID | None) -> Asignacion:
        """Un grupo puede quedar sin docentes; una entrega con un cambio propio, no."""
        if entrega_id is not None and not docentes:
            raise SinDocentes()
        return Asignacion(frozenset(docentes), entrega_id)

    def exigir_que_sean_de(self, docentes_de_la_comision: Collection[UUID]) -> None:
        """Levanta `DocenteAjeno` si alguno no está asignado a la comisión."""
        if not self.docentes <= set(docentes_de_la_comision):
            raise DocenteAjeno()


@dataclass(frozen=True)
class Renglon:
    """Un renglón del historial: quiénes figuraban antes y quiénes después.

    Con `entrega_id`, el cambio de docentes vale solo para esa entrega; si `nuevo` está vacío, se
    quitó.
    """

    hecho: Hecho
    firma: Firma
    anterior: frozenset[UUID]
    nuevo: frozenset[UUID]
    entrega_id: UUID | None = None


@dataclass
class Grupo:
    """Un grupo de una comisión para su trabajo práctico; su nombre es «Grupo N».

    Los `integrantes` son quienes figuran en él; lo integran de verdad los que siguen inscriptos
    (`ADR-044` §4). `renglones` tiene los cambios que todavía no se guardaron.
    """

    id: UUID
    trabajo_id: UUID
    comision_id: UUID
    numero: int
    integrantes: set[UUID] = field(default_factory=set)
    docentes: set[UUID] = field(default_factory=set)
    cambios_por_entrega: dict[UUID, set[UUID]] = field(default_factory=dict)
    renglones: list[Renglon] = field(default_factory=list, compare=False)

    def cambiar_integrantes(self, hecho: Hecho, nuevos: Collection[UUID], firma: Firma) -> None:
        """Reemplaza a los integrantes."""
        self.renglones.append(Renglon(hecho, firma, frozenset(self.integrantes), frozenset(nuevos)))
        self.integrantes = set(nuevos)

    def asignar(self, asignacion: Asignacion, firma: Firma) -> None:
        """Reemplaza a los docentes del grupo, o a los de una entrega (INV-TP-07).

        Sin docentes, la entrega vuelve a los del grupo. Lo que no cambia nada no se anota.
        """
        nuevos, entrega_id = asignacion.docentes, asignacion.entrega_id
        if entrega_id is None:
            antes, self.docentes = self.docentes, set(nuevos)
        else:
            antes = self.cambios_por_entrega.pop(entrega_id, set())
            if nuevos:
                self.cambios_por_entrega[entrega_id] = set(nuevos)
        if antes != nuevos:
            self.renglones.append(
                Renglon(Hecho.DOCENTES_CAMBIADOS, firma, frozenset(antes), nuevos, entrega_id)
            )

    def docentes_de(self, entrega_id: UUID) -> set[UUID]:
        """Quiénes evalúan esa entrega."""
        return self.cambios_por_entrega.get(entrega_id, self.docentes)
