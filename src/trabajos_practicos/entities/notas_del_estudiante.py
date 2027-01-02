"""Lo que un estudiante puede saber de un trabajo práctico: solo lo suyo y lo cerrado (`RF-34`)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID

from src.trabajos_practicos.entities.calculo_final import ResultadoFinal, calcular_final
from src.trabajos_practicos.entities.entregas_de_la_comision import (
    EntregasDeLaComision,
    EntregasDelEstudiante,
)
from src.trabajos_practicos.entities.evaluacion_de_entrega import (
    EstadoDeEntrega,
    EvaluacionDeEntrega,
)
from src.trabajos_practicos.entities.evaluacion_final import EvaluacionFinal
from src.trabajos_practicos.entities.grupo import Grupo
from src.trabajos_practicos.entities.notas import nota_cerrada
from src.trabajos_practicos.entities.trabajo_practico import TrabajoPractico


class EstadoParaEstudiante(StrEnum):
    """En qué está una nota para él; que los docentes ya evaluaron no se lo dice."""

    SIN_NOTA = "sin_nota"
    EN_REVISION = "en_revision"
    CERRADA = "cerrada"
    ANULADA = "anulada"


@dataclass(frozen=True)
class TrabajoEnComision:
    """Un trabajo práctico en la comisión donde lo cursa el estudiante."""

    trabajo: TrabajoPractico
    comision_id: UUID


@dataclass(frozen=True)
class MiGrupo:
    """El grupo donde está hoy, con los nombres de quienes siguen en la comisión."""

    grupo: Grupo
    integrantes: dict[UUID, str]
    final: EvaluacionFinal


@dataclass(frozen=True)
class NotasDelEstudiante:
    """Un trabajo práctico visto por un estudiante; `mi_grupo` es nulo si no tiene."""

    estudiante_id: UUID
    cursado: TrabajoEnComision
    entregas: EntregasDeLaComision
    mi_grupo: MiGrupo | None

    def mis_entregas(self) -> EntregasDelEstudiante:
        """Las notas que le cuentan, aunque sean de un grupo anterior."""
        grupo_id = self.cursado.trabajo.id if self.mi_grupo is None else self.mi_grupo.grupo.id
        return self.entregas.del_estudiante(self.estudiante_id, grupo_id)

    def entrega(self, entrega_id: UUID) -> tuple[EstadoParaEstudiante, EvaluacionDeEntrega | None]:
        """En qué está una entrega para él y, solo si está cerrada, su evaluación."""
        if entrega_id not in {entrega.id for entrega in self.entregas.vigentes}:
            return EstadoParaEstudiante.ANULADA, None
        cuenta = self.entregas.que_cuenta(entrega_id, self.estudiante_id)
        if cuenta is None:
            return EstadoParaEstudiante.SIN_NOTA, None
        if nota_cerrada(cuenta) is None:
            return EstadoParaEstudiante.EN_REVISION, None
        return EstadoParaEstudiante.CERRADA, cuenta

    def estado_de_la_final(self) -> EstadoParaEstudiante:
        """Cerrada solo si al cerrar se guardó una nota para él."""
        if self.mi_grupo is None:
            return EstadoParaEstudiante.SIN_NOTA
        final = self.mi_grupo.final
        if final.estado is EstadoDeEntrega.REABIERTA:
            return EstadoParaEstudiante.EN_REVISION
        if final.cerrada and final.de(self.estudiante_id).nota is not None:
            return EstadoParaEstudiante.CERRADA
        return EstadoParaEstudiante.SIN_NOTA

    def resultado(self, mi_grupo: MiGrupo) -> ResultadoFinal:
        """Su nota final con el cálculo."""
        final = mi_grupo.final
        return calcular_final(
            self.cursado.trabajo.pesos,
            self.mis_entregas(),
            final.de(self.estudiante_id),
            final.material,
        )
