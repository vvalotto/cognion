"""Presenter de la nota final: lo que un docente todavía no puede ver no sale del servidor."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from src.trabajos_practicos.entities.calculo_final import Calculo, ResultadoFinal
from src.trabajos_practicos.entities.docente_de_final import DocenteDeFinal
from src.trabajos_practicos.entities.evaluacion_final import RenglonFinal
from src.trabajos_practicos.entities.final_del_grupo import FinalDelGrupo, pendientes_de
from src.trabajos_practicos.entities.notas import redondear
from src.trabajos_practicos.entities.revision_final import RevisionFinal
from src.trabajos_practicos.interface_adapters.presenters.grupos_presenter import (
    PersonaSalida,
    nombrar_grupo,
)


@dataclass(frozen=True)
class CalculoSalida:
    """Cuánto aporta cada parte, con dos decimales."""

    entregas: Decimal
    oral: Decimal
    material: Decimal
    total: Decimal


@dataclass(frozen=True)
class NotaFinalSalida:
    """La nota final; sin `calculo` si faltó al oral."""

    valor: int
    nivel: str
    calculo: CalculoSalida | None


@dataclass(frozen=True)
class OralSalida:
    """Un docente que puso su nota; `nota` es nula si quien consulta todavía no la puede ver."""

    docente_id: UUID
    nombre: str
    nota: int | None


@dataclass(frozen=True)
class FinalDeEstudianteSalida:
    """Un integrante: su oral, qué le falta y, si ya se puede ver, su nota.

    `nota_oculta` dice que la nota está completa pero quien consulta todavía no la ve.
    """

    id: UUID
    nombre: str
    ausente: bool
    mi_oral: int | None
    otros_orales: list[OralSalida]
    falta: list[str]
    nota: NotaFinalSalida | None
    nota_oculta: bool


@dataclass(frozen=True)
class CambioFinalSalida:
    """Un renglón del historial."""

    hecho: str
    docente: str
    en: datetime
    estudiante: str | None
    anterior: str
    nuevo: str


@dataclass(frozen=True)
class FinalSalida:
    """La evaluación final de un grupo."""

    grupo_id: UUID
    grupo_nombre: str
    estado: str
    me_toca: bool
    material: str | None
    cerrada_por: str | None
    estudiantes: list[FinalDeEstudianteSalida]
    historial: list[CambioFinalSalida]


@dataclass(frozen=True)
class GrupoDelTableroFinalSalida:
    """Cómo va la nota final de un grupo."""

    id: UUID
    nombre: str
    integrantes: list[PersonaSalida]
    me_toca: bool
    estado: str
    pendientes: int


def presentar_final(revision: RevisionFinal) -> FinalSalida:
    """Arma la evaluación final según lo que puede ver quien consulta."""
    final, cerrada_por = revision.final, revision.cerrada_por()
    return FinalSalida(
        grupo_id=final.grupo.id,
        grupo_nombre=nombrar_grupo(final.grupo),
        estado=final.estado(),
        me_toca=DocenteDeFinal(final).le_toca(),
        material=final.evaluacion.material,
        cerrada_por=None if cerrada_por is None else revision.nombres[cerrada_por],
        estudiantes=[_presentar_estudiante(revision, e) for e in final.integrantes()],
        historial=[_presentar_cambio(renglon, revision.nombres) for renglon in revision.visible()],
    )


def presentar_tablero_final(finales: list[FinalDelGrupo]) -> list[GrupoDelTableroFinalSalida]:
    """Arma el tablero, con los grupos por número."""
    return [
        GrupoDelTableroFinalSalida(
            id=final.grupo.id,
            nombre=nombrar_grupo(final.grupo),
            integrantes=[PersonaSalida(*persona) for persona in final.integrantes().items()],
            me_toca=DocenteDeFinal(final).le_toca(),
            estado=final.estado(),
            pendientes=len(pendientes_de(final)),
        )
        for final in finales
    ]


def presentar_nota_final(resultado: ResultadoFinal) -> NotaFinalSalida | None:
    """Arma la nota; nulo si está pendiente."""
    if resultado.nota is None or resultado.nivel is None:
        return None
    return NotaFinalSalida(resultado.nota, resultado.nivel, _presentar_calculo(resultado.calculo))


def _presentar_calculo(calculo: Calculo | None) -> CalculoSalida | None:
    """Arma el cálculo; nulo si faltó al oral."""
    if calculo is None:
        return None
    return CalculoSalida(
        entregas=redondear(calculo.entregas),
        oral=redondear(calculo.oral),
        material=redondear(calculo.material),
        total=redondear(calculo.total),
    )


def _presentar_estudiante(revision: RevisionFinal, estudiante_id: UUID) -> FinalDeEstudianteSalida:
    """Arma un integrante."""
    final, docente = revision.final, DocenteDeFinal(revision.final)
    suya, resultado = final.evaluacion.de(estudiante_id), final.resultado(estudiante_id)
    nota, veo = presentar_nota_final(resultado), docente.ve_la_nota_de(estudiante_id)
    return FinalDeEstudianteSalida(
        id=estudiante_id,
        nombre=final.integrantes()[estudiante_id],
        ausente=suya.ausente,
        mi_oral=suya.orales.get(docente.id),
        otros_orales=_presentar_otros(revision, estudiante_id),
        falta=resultado.faltan,
        nota=nota if veo else None,
        nota_oculta=nota is not None and not veo,
    )


def _presentar_otros(revision: RevisionFinal, estudiante_id: UUID) -> list[OralSalida]:
    """Los docentes que ya pusieron su nota, sin quien consulta."""
    docente, evaluacion = DocenteDeFinal(revision.final), revision.final.evaluacion
    veo = docente.ve_los_orales_de(estudiante_id)
    otros = [
        OralSalida(docente_id, revision.nombres[docente_id], nota if veo else None)
        for docente_id, nota in evaluacion.de(estudiante_id).orales.items()
        if docente_id != docente.id
    ]
    return sorted(otros, key=lambda oral: oral.nombre.casefold())


def _presentar_cambio(renglon: RenglonFinal, nombres: dict[UUID, str]) -> CambioFinalSalida:
    """Arma un renglón del historial."""
    quien = renglon.estudiante_id
    return CambioFinalSalida(
        hecho=renglon.hecho,
        docente=nombres[renglon.firma.docente_id],
        en=renglon.firma.en,
        estudiante=None if quien is None else nombres[quien],
        anterior=renglon.anterior,
        nuevo=renglon.nuevo,
    )
