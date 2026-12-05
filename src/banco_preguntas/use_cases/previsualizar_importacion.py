"""Caso de uso: vista previa de una importación de preguntas (`US-MF-01`)."""

from __future__ import annotations

from collections.abc import Sequence
from uuid import UUID

from src.banco_preguntas.entities.errors import BancoNoExiste, MateriaNoAutorizada
from src.banco_preguntas.entities.importacion_preguntas import (
    AnalisisDeImportacion,
    LecturaDePregunta,
    analizar_importacion,
)
from src.banco_preguntas.entities.ports.banco_repository_port import BancoRepositoryPort
from src.banco_preguntas.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.banco_preguntas.entities.ports.pregunta_repository_port import PreguntaRepositoryPort


class PrevisualizarImportacionUseCase:
    """Autoriza al docente y analiza el archivo contra el banco, sin escribir."""

    def __init__(
        self,
        banco_repositorio: BancoRepositoryPort,
        pregunta_repositorio: PreguntaRepositoryPort,
        comision_consulta: ComisionConsultaPort,
    ) -> None:
        """Recibe los repositorios de bancos, preguntas y el puerto de Comisión."""
        self._banco_repositorio = banco_repositorio
        self._pregunta_repositorio = pregunta_repositorio
        self._comision_consulta = comision_consulta

    async def execute(
        self,
        banco_id: UUID,
        lecturas: Sequence[LecturaDePregunta],
        docente_id: UUID | None = None,
    ) -> AnalisisDeImportacion:
        """Devuelve qué se importaría.

        Levanta `BancoNoExiste`, o `MateriaNoAutorizada` si `docente_id` no tiene ninguna
        Comisión asignada en la materia del banco. La autorización se comprueba también con un
        archivo rechazado (sin lecturas).
        """
        banco = await self._banco_repositorio.obtener_por_id(banco_id)
        if banco is None:
            raise BancoNoExiste(banco_id)
        if docente_id is not None and not await self._comision_consulta.esta_asignado_a_materia(
            docente_id, banco.materia_id
        ):
            raise MateriaNoAutorizada(banco.materia_id)

        activas = await self._pregunta_repositorio.filtrar(banco_id=banco_id)
        return analizar_importacion(lecturas, activas.preguntas)
