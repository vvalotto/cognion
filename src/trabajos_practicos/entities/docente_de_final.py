"""Un docente frente a la evaluación final de un grupo: qué ve, qué carga y cuándo cierra."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from uuid import UUID

from src.trabajos_practicos.entities.errors import (
    EstudianteNoIntegra,
    NoEvaluaAlGrupo,
    NotaCambiada,
    NotaFinalCerrada,
    NotasPendientes,
)
from src.trabajos_practicos.entities.evaluacion_de_entrega import Valor
from src.trabajos_practicos.entities.final_del_grupo import FinalDelGrupo


@dataclass(frozen=True)
class DocenteDeFinal:
    """Quien abrió la evaluación final: el que firma."""

    final: FinalDelGrupo

    @property
    def id(self) -> UUID:
        """Su cuenta."""
        return self.final.grupos.firma.docente_id

    def le_toca(self) -> bool:
        """Si es docente del grupo."""
        return self.id in self.final.docentes()

    def ve_los_orales_de(self, estudiante_id: UUID) -> bool:
        """Si ya puede ver lo que pusieron los demás (INV-TP-09)."""
        evaluacion = self.final.evaluacion
        return evaluacion.cerrada or self.id in evaluacion.de(estudiante_id).orales

    def ve_la_nota_de(self, estudiante_id: UUID) -> bool:
        """Como los orales; la de un ausente no depende de ellos."""
        ausente = self.final.evaluacion.de(estudiante_id).ausente
        return ausente or self.ve_los_orales_de(estudiante_id)

    def exigir_que_le_toque(self) -> None:
        """Levanta `NoEvaluaAlGrupo` si no es docente del grupo."""
        if self.id not in self.final.docentes():
            raise NoEvaluaAlGrupo()

    def exigir_que_pueda_modificar(self) -> None:
        """Le toca el grupo y la nota final no está cerrada."""
        self.exigir_que_le_toque()
        if self.final.evaluacion.cerrada:
            raise NotaFinalCerrada([f"Grupo {self.final.grupo.numero}"])

    def evaluar_material(self, valor: Valor) -> None:
        """Pone o cambia el material del grupo."""
        self.final.evaluacion.evaluar_material(valor, self.final.grupos.firma)

    def poner_oral(self, estudiante_id: UUID, nota: int) -> None:
        """Pone o cambia su nota para el oral de un integrante."""
        _exigir_que_integre(self.final, estudiante_id)
        self.final.evaluacion.poner_oral(estudiante_id, nota, self.final.grupos.firma)

    def marcar_ausencia(self, estudiante_id: UUID, ausente: bool) -> None:
        """Marca que un integrante no se presentó al oral, o lo deshace."""
        _exigir_que_integre(self.final, estudiante_id)
        self.final.evaluacion.marcar_ausencia(estudiante_id, ausente, self.final.grupos.firma)

    def cerrar(self, vistas: Mapping[UUID, int]) -> None:
        """Cierra si nadie está pendiente y las notas que vio son las de ahora."""
        self.exigir_que_pueda_modificar()
        integrantes = self.final.integrantes()
        resultados = {e: self.final.resultado(e) for e in integrantes}
        faltas = {integrantes[e]: r.faltan for e, r in resultados.items() if r.faltan}
        if faltas:
            raise NotasPendientes(faltas)
        notas = {e: r.nota for e, r in resultados.items() if r.nota is not None}
        if vistas != {e: nota for e, nota in notas.items() if self.ve_la_nota_de(e)}:
            raise NotaCambiada()
        self.final.evaluacion.cerrar(notas, self.final.grupos.firma)


def _exigir_que_integre(final: FinalDelGrupo, estudiante_id: UUID) -> None:
    """Levanta `EstudianteNoIntegra` si el estudiante no es del grupo."""
    if estudiante_id not in final.integrantes():
        raise EstudianteNoIntegra(estudiante_id)
