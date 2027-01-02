"""Presenter del tablero: el estado de cada grupo, con su nota solo si está cerrada."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from src.trabajos_practicos.entities.grupo import Grupo
from src.trabajos_practicos.entities.tablero import Tablero
from src.trabajos_practicos.interface_adapters.presenters.evaluacion_presenter import (
    DocenteQueEvaluaSalida,
    presentar_evaluadores,
    presentar_integrantes,
)
from src.trabajos_practicos.interface_adapters.presenters.grupos_presenter import (
    PersonaSalida,
    nombrar_grupo,
)
from src.trabajos_practicos.interface_adapters.presenters.notas_presenter import (
    NotaSalida,
    presentar_nota,
)


@dataclass(frozen=True)
class GrupoDelTableroSalida:
    """Un grupo y cómo va para quien consulta; `nota` solo si su entrega está cerrada."""

    id: UUID
    nombre: str
    integrantes: list[PersonaSalida]
    docentes: list[DocenteQueEvaluaSalida]
    me_toca: bool
    estado: str
    confirme: bool
    criterios_marcados: int
    nota: NotaSalida | None


@dataclass(frozen=True)
class TableroSalida:
    """Los grupos de la comisión en una entrega."""

    entrega_id: UUID
    grupos: list[GrupoDelTableroSalida]


def presentar_tablero(tablero: Tablero) -> TableroSalida:
    """Arma el tablero, con los grupos por número."""
    return TableroSalida(
        entrega_id=tablero.entrega_id,
        grupos=[_presentar_grupo(grupo, tablero) for grupo in tablero.grupos.grupos],
    )


def _presentar_grupo(grupo: Grupo, tablero: Tablero) -> GrupoDelTableroSalida:
    """Arma un grupo del tablero."""
    personas, nota = tablero.grupos.participantes, tablero.nota_de(grupo)
    return GrupoDelTableroSalida(
        id=grupo.id,
        nombre=nombrar_grupo(grupo),
        integrantes=presentar_integrantes(grupo, personas),
        docentes=presentar_evaluadores(
            tablero.evaluadores(grupo), tablero.evaluacion_de(grupo).confirmaron(), personas
        ),
        me_toca=tablero.me_toca(grupo),
        estado=tablero.estado_de(grupo),
        confirme=tablero.confirme(grupo),
        criterios_marcados=tablero.marcados(grupo),
        nota=None if nota is None else presentar_nota(nota),
    )
