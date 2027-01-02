"""La evaluación final de un grupo: la nota de cada integrante y qué falta (`RF-33`)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID

from src.trabajos_practicos.entities.calculo_final import ResultadoFinal, calcular_final
from src.trabajos_practicos.entities.entregas_de_la_comision import EntregasDeLaComision
from src.trabajos_practicos.entities.evaluacion_de_entrega import EstadoDeEntrega
from src.trabajos_practicos.entities.evaluacion_final import EvaluacionFinal
from src.trabajos_practicos.entities.grupo import Grupo
from src.trabajos_practicos.entities.grupos_de_la_comision import GruposDeLaComision


class EstadoDeFinal(StrEnum):
    """En qué está la nota final de un grupo."""

    CON_PENDIENTES = "con_pendientes"
    LISTA_PARA_CERRAR = "lista_para_cerrar"
    CERRADA = "cerrada"
    REABIERTA = "reabierta"


@dataclass(frozen=True)
class FinalDelGrupo:
    """La evaluación final con lo que hace falta para calcular las notas."""

    grupos: GruposDeLaComision
    grupo: Grupo
    entregas: EntregasDeLaComision
    evaluacion: EvaluacionFinal

    def docentes(self) -> set[UUID]:
        """Los docentes del grupo que siguen en la comisión; no cuentan los cambios por entrega."""
        return self.grupo.docentes & self.grupos.participantes.docentes.keys()

    def integrantes(self) -> dict[UUID, str]:
        """Los estudiantes del grupo que siguen en la comisión, en orden alfabético."""
        estudiantes = self.grupos.participantes.estudiantes
        return {e: nombre for e, nombre in estudiantes.items() if e in self.grupo.integrantes}

    def resultado(self, estudiante_id: UUID) -> ResultadoFinal:
        """Su nota final, o qué le falta."""
        return calcular_final(
            self.grupos.trabajo.pesos,
            self.entregas.del_estudiante(estudiante_id, self.grupo.id),
            self.evaluacion.de(estudiante_id),
            self.evaluacion.material,
        )

    def estado(self) -> EstadoDeFinal:
        """El estado para mostrar."""
        if self.evaluacion.estado is not EstadoDeEntrega.EN_CURSO:
            return EstadoDeFinal(self.evaluacion.estado.value)
        return (
            EstadoDeFinal.CON_PENDIENTES if pendientes_de(self) else EstadoDeFinal.LISTA_PARA_CERRAR
        )


def pendientes_de(final: FinalDelGrupo) -> list[UUID]:
    """Los integrantes a los que les falta algo para tener la nota."""
    return [e for e in final.integrantes() if final.resultado(e).faltan]
