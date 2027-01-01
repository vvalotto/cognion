"""Cómo va una entrega en una comisión: el estado de cada grupo para el docente que consulta."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from uuid import UUID

from src.trabajos_practicos.entities.evaluacion_de_entrega import EvaluacionDeEntrega
from src.trabajos_practicos.entities.grupo import Grupo
from src.trabajos_practicos.entities.grupos_de_la_comision import GruposDeLaComision


class EstadoDeGrupo(StrEnum):
    """En qué está un grupo; los dos últimos son de los que evalúan otros docentes."""

    SIN_EMPEZAR = "sin_empezar"
    A_MEDIAS = "a_medias"
    FALTA_OTRO_DOCENTE = "falta_otro_docente"
    LISTA_PARA_CERRAR = "lista_para_cerrar"
    SIN_EVALUAR = "sin_evaluar"
    CON_CONFIRMACIONES = "con_confirmaciones"


@dataclass(frozen=True)
class Tablero:
    """Los grupos de una comisión con sus evaluaciones de una entrega."""

    grupos: GruposDeLaComision
    entrega_id: UUID
    evaluaciones: dict[UUID, EvaluacionDeEntrega]

    def evaluacion_de(self, grupo: Grupo) -> EvaluacionDeEntrega:
        """La del grupo; vacía si nadie empezó."""
        return self.evaluaciones.get(grupo.id, EvaluacionDeEntrega(grupo.id, self.entrega_id))

    def evaluadores(self, grupo: Grupo) -> set[UUID]:
        """Los docentes a los que les toca el grupo."""
        return self.grupos.evaluadores(grupo, self.entrega_id)

    def me_toca(self, grupo: Grupo) -> bool:
        """Si lo evalúa quien consulta."""
        return self.grupos.firma.docente_id in self.evaluadores(grupo)

    def marcados(self, grupo: Grupo) -> int:
        """Cuántos criterios marcó quien consulta."""
        return len(self.evaluacion_de(grupo).de(self.grupos.firma.docente_id).valores)

    def estado_de(self, grupo: Grupo) -> EstadoDeGrupo:
        """El estado del grupo para quien consulta."""
        evaluadores = self.evaluadores(grupo)
        confirmaron = self.evaluacion_de(grupo).confirmaron() & evaluadores
        if not self.me_toca(grupo):
            return EstadoDeGrupo.CON_CONFIRMACIONES if confirmaron else EstadoDeGrupo.SIN_EVALUAR
        if self.grupos.firma.docente_id not in confirmaron:
            return EstadoDeGrupo.A_MEDIAS if self.marcados(grupo) else EstadoDeGrupo.SIN_EMPEZAR
        if confirmaron != evaluadores:
            return EstadoDeGrupo.FALTA_OTRO_DOCENTE
        return EstadoDeGrupo.LISTA_PARA_CERRAR
