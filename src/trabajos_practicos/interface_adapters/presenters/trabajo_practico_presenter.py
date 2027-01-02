"""Presenter de Trabajos prácticos (`ADR-031`): entidades -> tipos de salida de la API."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from src.trabajos_practicos.entities.trabajo_practico import Aplicacion, Entrega, TrabajoPractico
from src.trabajos_practicos.use_cases.detalle_de_trabajo import DetalleDeTrabajo


@dataclass(frozen=True)
class PesosSalida:
    """Los pesos de la nota final, en porcentaje."""

    entregas: int
    oral: int
    material: int


@dataclass(frozen=True)
class CriterioSalida:
    """Un criterio de la rúbrica."""

    id: UUID
    texto: str


@dataclass(frozen=True)
class EntregaSalida:
    """Una entrega con su rúbrica."""

    id: UUID
    nombre: str
    consigna: str
    criterios: list[CriterioSalida]
    rubrica_fija: bool


@dataclass(frozen=True)
class AplicacionSalida:
    """Una comisión donde se usa el trabajo; `abierta` dice si todavía admite cambios."""

    comision_id: UUID
    horario: str
    abierta: bool
    entregas_anuladas: list[UUID]


@dataclass(frozen=True)
class TrabajoPracticoSalida:
    """El trabajo práctico completo."""

    id: UUID
    materia_id: UUID
    materia_nombre: str
    nombre: str
    pesos: PesosSalida
    entregas: list[EntregaSalida]
    aplicaciones: list[AplicacionSalida]


@dataclass(frozen=True)
class TrabajoPracticoResumenSalida:
    """Un trabajo práctico del listado."""

    id: UUID
    nombre: str
    cantidad_entregas: int
    comisiones_ids: list[UUID]


def presentar_resumen(trabajo: TrabajoPractico) -> TrabajoPracticoResumenSalida:
    """Arma el renglón del listado."""
    return TrabajoPracticoResumenSalida(
        id=trabajo.id,
        nombre=trabajo.nombre,
        cantidad_entregas=len(trabajo.entregas),
        comisiones_ids=[aplicacion.comision_id for aplicacion in trabajo.aplicaciones],
    )


def presentar_detalle(detalle: DetalleDeTrabajo) -> TrabajoPracticoSalida:
    """Arma el trabajo completo."""
    trabajo = detalle.trabajo
    return TrabajoPracticoSalida(
        id=trabajo.id,
        materia_id=trabajo.materia_id,
        materia_nombre=detalle.materia_nombre,
        nombre=trabajo.nombre,
        pesos=PesosSalida(trabajo.pesos.entregas, trabajo.pesos.oral, trabajo.pesos.material),
        entregas=[_presentar_entrega(entrega) for entrega in trabajo.entregas],
        aplicaciones=sorted(
            (_presentar_aplicacion(a, detalle) for a in trabajo.aplicaciones),
            key=lambda aplicacion: aplicacion.horario,
        ),
    )


def _presentar_entrega(entrega: Entrega) -> EntregaSalida:
    """Arma una entrega con sus criterios en orden."""
    return EntregaSalida(
        id=entrega.id,
        nombre=entrega.nombre,
        consigna=entrega.consigna,
        criterios=[CriterioSalida(c.id, c.texto) for c in entrega.criterios],
        rubrica_fija=entrega.rubrica_fija,
    )


def _presentar_aplicacion(aplicacion: Aplicacion, detalle: DetalleDeTrabajo) -> AplicacionSalida:
    """Arma una comisión con lo que tiene anulado."""
    comision = detalle.comisiones.get(aplicacion.comision_id)
    return AplicacionSalida(
        comision_id=aplicacion.comision_id,
        horario="" if comision is None else comision.horario,
        abierta=comision is not None and comision.abierta,
        entregas_anuladas=[anulacion.entrega_id for anulacion in aplicacion.anulaciones],
    )
