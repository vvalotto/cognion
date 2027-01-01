"""Presenter del resumen: las mismas notas para la pantalla y para el PDF."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from fractions import Fraction
from uuid import UUID

from src.trabajos_practicos.entities.calculo_final import nota_del_oral
from src.trabajos_practicos.entities.docente_de_final import DocenteDeFinal
from src.trabajos_practicos.entities.final_del_grupo import FinalDelGrupo
from src.trabajos_practicos.entities.notas import redondear
from src.trabajos_practicos.entities.resumen import (
    Casillero,
    Pendiente,
    ResumenDeLaComision,
    notas_cerradas,
    promedio_de,
)
from src.trabajos_practicos.entities.trabajo_practico import Entrega
from src.trabajos_practicos.interface_adapters.presenters.grupos_presenter import nombrar_grupo
from src.trabajos_practicos.interface_adapters.presenters.notas_presenter import (
    NotaSalida,
    presentar_nota,
)
from src.trabajos_practicos.use_cases.detalle_de_trabajo import DetalleDeTrabajo


@dataclass(frozen=True)
class TotalesSalida:
    """Cuánto se lleva cerrado; el promedio es de las entregas cerradas."""

    entregas_cerradas: int
    entregas: int
    promedio: Decimal | None
    finales_cerradas: int
    grupos: int


@dataclass(frozen=True)
class EntregaDelResumenSalida:
    """Una entrega del trabajo, en orden."""

    id: UUID
    nombre: str
    anulada: bool


@dataclass(frozen=True)
class CasilleroSalida:
    """Un grupo en una entrega; `nota` solo si está cerrada."""

    estado: str
    nota: NotaSalida | None


@dataclass(frozen=True)
class GrupoDelResumenSalida:
    """Un grupo, con un casillero por entrega en el mismo orden."""

    id: UUID
    nombre: str
    casilleros: list[CasilleroSalida]
    promedio: Decimal | None


@dataclass(frozen=True)
class EstudianteDelResumenSalida:
    """De dónde sale la nota final de un estudiante.

    `oral_oculto`: hay notas que quien consulta todavía no puede ver. `cerrada` es la nota final
    del grupo: mientras no lo esté, `nota` puede cambiar.
    """

    id: UUID
    nombre: str
    grupo_nombre: str
    entregas: Decimal | None
    oral: Decimal | None
    oral_oculto: bool
    ausente: bool
    material: str | None
    nota: int | None
    nivel: str | None
    cerrada: bool


@dataclass(frozen=True)
class ResumenSalida:
    """Todas las notas de la comisión, con quién las pidió y cuándo."""

    materia_nombre: str
    horario: str
    trabajo_nombre: str
    emitido_por: str
    emitido_en: datetime
    totales: TotalesSalida
    entregas: list[EntregaDelResumenSalida]
    grupos: list[GrupoDelResumenSalida]
    estudiantes: list[EstudianteDelResumenSalida]


@dataclass(frozen=True)
class PendienteSalida:
    """Qué queda sin cerrar y en cuántos grupos."""

    nombre: str
    grupos: int


def presentar_resumen(resumen: ResumenDeLaComision, detalle: DetalleDeTrabajo) -> ResumenSalida:
    """Arma el resumen según lo que puede ver quien consulta."""
    grupos, vigentes = resumen.grupos, resumen.vigentes
    entregas = detalle.trabajo.entregas
    return ResumenSalida(
        materia_nombre=detalle.materia_nombre,
        horario=detalle.comisiones[grupos.comision_id].horario,
        trabajo_nombre=detalle.trabajo.nombre,
        emitido_por=grupos.participantes.docentes[grupos.firma.docente_id],
        emitido_en=grupos.firma.en,
        totales=_presentar_totales(resumen),
        entregas=[EntregaDelResumenSalida(e.id, e.nombre, e.id not in vigentes) for e in entregas],
        grupos=[_presentar_grupo(resumen, final, entregas) for final in resumen.finales],
        estudiantes=[
            _presentar_estudiante(final, quien, nombre)
            for final in resumen.finales
            for quien, nombre in final.integrantes().items()
        ],
    )


def presentar_pendientes(pendientes: list[Pendiente]) -> list[PendienteSalida]:
    """Nombra lo que falta cerrar."""
    return [PendienteSalida(p.entrega or "Nota final", p.grupos) for p in pendientes]


def _presentar_totales(resumen: ResumenDeLaComision) -> TotalesSalida:
    """Arma los totales."""
    notas, grupos = notas_cerradas(resumen), len(resumen.finales)
    return TotalesSalida(
        entregas_cerradas=len(notas),
        entregas=len(resumen.vigentes) * grupos,
        promedio=_redondear(promedio_de(notas)),
        finales_cerradas=sum(final.evaluacion.cerrada for final in resumen.finales),
        grupos=grupos,
    )


def _presentar_grupo(
    resumen: ResumenDeLaComision, final: FinalDelGrupo, entregas: list[Entrega]
) -> GrupoDelResumenSalida:
    """Arma un grupo, también con las entregas anuladas."""
    return GrupoDelResumenSalida(
        id=final.grupo.id,
        nombre=nombrar_grupo(final.grupo),
        casilleros=[
            _presentar_casillero(resumen.casillero(final, entrega.id)) for entrega in entregas
        ],
        promedio=_redondear(promedio_de(resumen.notas_de(final))),
    )


def _presentar_casillero(casillero: Casillero) -> CasilleroSalida:
    """Arma un casillero."""
    nota = None if casillero.nota is None else presentar_nota(casillero.nota)
    return CasilleroSalida(casillero.estado, nota)


def _presentar_estudiante(
    final: FinalDelGrupo, quien: UUID, nombre: str
) -> EstudianteDelResumenSalida:
    """Arma un estudiante, sin lo que quien consulta todavía no puede ver."""
    docente, evaluacion = DocenteDeFinal(final), final.evaluacion
    suya, veo = evaluacion.de(quien), docente.ve_los_orales_de(quien)
    resultado, veo_la_nota = final.resultado(quien), docente.ve_la_nota_de(quien)
    oral = None if suya.ausente else nota_del_oral(suya)
    return EstudianteDelResumenSalida(
        id=quien,
        nombre=nombre,
        grupo_nombre=nombrar_grupo(final.grupo),
        entregas=_redondear(final.entregas.del_estudiante(quien, final.grupo.id).promedio()),
        oral=_redondear(oral) if veo else None,
        oral_oculto=oral is not None and not veo,
        ausente=suya.ausente,
        material=evaluacion.material,
        nota=resultado.nota if veo_la_nota else None,
        nivel=resultado.nivel if veo_la_nota else None,
        cerrada=evaluacion.cerrada,
    )


def _redondear(nota: Fraction | None) -> Decimal | None:
    """Con dos decimales; nulo si no hay."""
    return None if nota is None else redondear(nota)
