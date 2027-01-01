"""Agregado `EvaluacionFinal`: el oral de cada estudiante y el material de un grupo (`RF-32`)."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from uuid import UUID

from src.trabajos_practicos.entities.errors import NotaFinalNoCerrada, NotaOralInvalida
from src.trabajos_practicos.entities.evaluacion_de_entrega import EstadoDeEntrega, Valor
from src.trabajos_practicos.entities.grupo import Firma

NOTAS_DEL_ORAL = range(1, 11)


class HechoFinal(StrEnum):
    """Qué cambió en una evaluación final."""

    MATERIAL_EVALUADO = "material_evaluado"
    ORAL_PUESTO = "oral_puesto"
    AUSENCIA_MARCADA = "ausencia_marcada"
    AUSENCIA_QUITADA = "ausencia_quitada"
    ESTUDIANTE_RECIBIDO = "estudiante_recibido"
    NOTA_GUARDADA = "nota_guardada"
    FINAL_CERRADA = "final_cerrada"
    FINAL_REABIERTA = "final_reabierta"


@dataclass(frozen=True)
class RenglonFinal:
    """Un renglón del historial, de solo agregar; `estudiante_id` si es de uno en particular."""

    hecho: HechoFinal
    firma: Firma
    estudiante_id: UUID | None = None
    anterior: str = ""
    nuevo: str = ""


@dataclass
class FinalDeEstudiante:
    """Lo que tiene cargado un estudiante; `nota` es la que quedó al cerrar."""

    orales: dict[UUID, int] = field(default_factory=dict)
    ausente: bool = False
    nota: int | None = None


@dataclass
class EvaluacionFinal:
    """La evaluación final de un grupo.

    Comprobar que no esté cerrada le toca a quien la abre. Repetir un cambio no hace nada.
    `renglones` tiene lo que todavía no se guardó en el historial.
    """

    grupo_id: UUID
    material: Valor | None = None
    por_estudiante: dict[UUID, FinalDeEstudiante] = field(default_factory=dict)
    estado: EstadoDeEntrega = EstadoDeEntrega.EN_CURSO
    renglones: list[RenglonFinal] = field(default_factory=list, compare=False)

    @property
    def cerrada(self) -> bool:
        """Si los estudiantes ya ven su nota."""
        return self.estado is EstadoDeEntrega.CERRADA

    def de(self, estudiante_id: UUID) -> FinalDeEstudiante:
        """Lo cargado para ese estudiante; vacío si no hay nada."""
        return self.por_estudiante.get(estudiante_id, FinalDeEstudiante())

    def evaluar_material(self, valor: Valor, firma: Firma) -> None:
        """Pone o cambia el material, que es uno solo para el grupo."""
        if self.material is valor:
            return
        anterior, self.material = self.material or "", valor
        self.renglones.append(
            RenglonFinal(HechoFinal.MATERIAL_EVALUADO, firma, None, anterior, valor)
        )

    def poner_oral(self, estudiante_id: UUID, nota: int, firma: Firma) -> None:
        """Pone o cambia la nota de quien firma."""
        if nota not in NOTAS_DEL_ORAL:
            raise NotaOralInvalida()
        orales = _parte_de(self, estudiante_id).orales
        anterior = orales.get(firma.docente_id)
        if anterior == nota:
            return
        orales[firma.docente_id] = nota
        self.renglones.append(
            RenglonFinal(
                HechoFinal.ORAL_PUESTO, firma, estudiante_id, str(anterior or ""), str(nota)
            )
        )

    def marcar_ausencia(self, estudiante_id: UUID, ausente: bool, firma: Firma) -> None:
        """Marca o quita la ausencia al oral; las notas que tuviera se conservan (INV-TP-14)."""
        suya = _parte_de(self, estudiante_id)
        if suya.ausente is ausente:
            return
        suya.ausente = ausente
        hecho = HechoFinal.AUSENCIA_MARCADA if ausente else HechoFinal.AUSENCIA_QUITADA
        self.renglones.append(RenglonFinal(hecho, firma, estudiante_id))

    def recibir(self, estudiante_id: UUID, origen: EvaluacionFinal, firma: Firma) -> None:
        """Trae lo que un estudiante tenía cargado en el grupo que deja."""
        suya = origen.por_estudiante.pop(estudiante_id, None)
        if suya is None:
            return
        self.por_estudiante[estudiante_id] = suya
        self.renglones.append(RenglonFinal(HechoFinal.ESTUDIANTE_RECIBIDO, firma, estudiante_id))

    def cerrar(self, notas: Mapping[UUID, int], firma: Firma) -> None:
        """Guarda la nota de cada estudiante; al historial van las que cambiaron."""
        for estudiante_id, nota in notas.items():
            suya = _parte_de(self, estudiante_id)
            if suya.nota != nota:
                self.renglones.append(
                    RenglonFinal(
                        HechoFinal.NOTA_GUARDADA,
                        firma,
                        estudiante_id,
                        str(suya.nota or ""),
                        str(nota),
                    )
                )
                suya.nota = nota
        self.estado = EstadoDeEntrega.CERRADA
        self.renglones.append(RenglonFinal(HechoFinal.FINAL_CERRADA, firma))

    def reabrir(self, firma: Firma) -> None:
        """Permite volver a corregir."""
        if not self.cerrada:
            raise NotaFinalNoCerrada()
        self.estado = EstadoDeEntrega.REABIERTA
        self.renglones.append(RenglonFinal(HechoFinal.FINAL_REABIERTA, firma))


def _parte_de(final: EvaluacionFinal, estudiante_id: UUID) -> FinalDeEstudiante:
    """La parte de ese estudiante; la agrega si no tenía nada."""
    return final.por_estudiante.setdefault(estudiante_id, FinalDeEstudiante())
