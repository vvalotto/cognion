"""El resumen de una comisión: las notas de todos los grupos y qué falta cerrar (`RF-33`)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from fractions import Fraction
from uuid import UUID

from src.trabajos_practicos.entities.evaluacion_de_entrega import EstadoDeEntrega
from src.trabajos_practicos.entities.final_del_grupo import FinalDelGrupo
from src.trabajos_practicos.entities.grupos_de_la_comision import GruposDeLaComision
from src.trabajos_practicos.entities.notas import nota_cerrada, promedio


class EstadoEnResumen(StrEnum):
    """En qué está la entrega de un grupo; solo una cerrada tiene nota."""

    SIN_CERRAR = "sin_cerrar"
    EN_REVISION = "en_revision"
    CERRADA = "cerrada"
    ANULADA = "anulada"


@dataclass(frozen=True)
class Casillero:
    """Un grupo en una entrega."""

    estado: EstadoEnResumen
    nota: Fraction | None = None


@dataclass(frozen=True)
class Pendiente:
    """Cuántos grupos faltan cerrar en una entrega, o en la nota final si `entrega` es nulo."""

    entrega: str | None
    grupos: int


_ESTADOS = {
    EstadoDeEntrega.EN_CURSO: EstadoEnResumen.SIN_CERRAR,
    EstadoDeEntrega.REABIERTA: EstadoEnResumen.EN_REVISION,
    EstadoDeEntrega.CERRADA: EstadoEnResumen.CERRADA,
}


@dataclass(frozen=True)
class ResumenDeLaComision:
    """Los grupos de la comisión, cada uno con sus entregas y su evaluación final.

    `vigentes` son las entregas que cuentan, con su nombre y en orden.
    """

    grupos: GruposDeLaComision
    finales: list[FinalDelGrupo]
    vigentes: dict[UUID, str]

    def casillero(self, final: FinalDelGrupo, entrega_id: UUID) -> Casillero:
        """Cómo está un grupo en una entrega."""
        if entrega_id not in self.vigentes:
            return Casillero(EstadoEnResumen.ANULADA)
        evaluacion = final.entregas.de_un_grupo(entrega_id, final.grupo.id)
        return Casillero(_ESTADOS[evaluacion.estado], nota_cerrada(evaluacion))

    def notas_de(self, final: FinalDelGrupo) -> list[Fraction]:
        """Las notas cerradas del grupo, sin las entregas anuladas."""
        casilleros = (self.casillero(final, entrega_id) for entrega_id in self.vigentes)
        return [casillero.nota for casillero in casilleros if casillero.nota is not None]


def notas_cerradas(resumen: ResumenDeLaComision) -> list[Fraction]:
    """Las de todos los grupos, sin las entregas anuladas."""
    return [nota for final in resumen.finales for nota in resumen.notas_de(final)]


def pendientes_en(resumen: ResumenDeLaComision) -> list[Pendiente]:
    """Las entregas, y después la nota final, con algún grupo sin cerrar."""
    finales = resumen.finales
    faltan = [
        Pendiente(nombre, sum(resumen.casillero(f, entrega_id).nota is None for f in finales))
        for entrega_id, nombre in resumen.vigentes.items()
    ]
    faltan.append(Pendiente(None, sum(not f.evaluacion.cerrada for f in finales)))
    return [pendiente for pendiente in faltan if pendiente.grupos]


def promedio_de(notas: list[Fraction]) -> Fraction | None:
    """El promedio; `None` si no hay ninguna."""
    return promedio(notas) if notas else None
