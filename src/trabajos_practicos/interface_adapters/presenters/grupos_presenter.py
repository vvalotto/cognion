"""Presenter de los grupos (`ADR-031`): solo muestra a quienes hoy están en la comisión."""

from __future__ import annotations

from collections.abc import Collection
from dataclasses import dataclass
from uuid import UUID

from src.trabajos_practicos.entities.grupo import Grupo
from src.trabajos_practicos.entities.grupos_de_la_comision import GruposDeLaComision


@dataclass(frozen=True)
class PersonaSalida:
    """Un estudiante o un docente."""

    id: UUID
    nombre: str


@dataclass(frozen=True)
class DocentesDeEntregaSalida:
    """Quiénes evalúan una entrega en lugar de los docentes del grupo."""

    entrega_id: UUID
    docentes: list[PersonaSalida]


@dataclass(frozen=True)
class GrupoSalida:
    """Un grupo con sus integrantes y quiénes lo evalúan."""

    id: UUID
    nombre: str
    integrantes: list[PersonaSalida]
    docentes: list[PersonaSalida]
    cambios_por_entrega: list[DocentesDeEntregaSalida]


@dataclass(frozen=True)
class GruposSalida:
    """Los grupos de una comisión, quiénes no tienen y qué docentes se pueden asignar."""

    grupos: list[GrupoSalida]
    sin_grupo: list[PersonaSalida]
    docentes: list[PersonaSalida]
    evaluacion_empezada: bool


def presentar_grupos(grupos: GruposDeLaComision) -> GruposSalida:
    """Arma todos los grupos de la comisión."""
    personas = grupos.participantes
    return GruposSalida(
        grupos=[_presentar_grupo(grupo, grupos) for grupo in grupos.grupos],
        sin_grupo=_elegir(personas.estudiantes, grupos.sin_grupo()),
        docentes=_elegir(personas.docentes, personas.docentes),
        evaluacion_empezada=grupos.evaluacion_empezada,
    )


def _presentar_grupo(grupo: Grupo, grupos: GruposDeLaComision) -> GrupoSalida:
    """Arma un grupo; los cambios van en el orden de las entregas."""
    personas = grupos.participantes
    return GrupoSalida(
        id=grupo.id,
        nombre=f"Grupo {grupo.numero}",
        integrantes=_elegir(personas.estudiantes, grupo.integrantes),
        docentes=_elegir(personas.docentes, grupo.docentes),
        cambios_por_entrega=[
            DocentesDeEntregaSalida(
                entrega.id, _elegir(personas.docentes, grupo.docentes_de(entrega.id))
            )
            for entrega in grupos.trabajo.entregas
            if entrega.id in grupo.cambios_por_entrega
        ],
    )


def _elegir(nombres: dict[UUID, str], ids: Collection[UUID]) -> list[PersonaSalida]:
    """Las personas con esos ids, en el orden alfabético que ya traen."""
    return [PersonaSalida(quien, nombre) for quien, nombre in nombres.items() if quien in ids]
