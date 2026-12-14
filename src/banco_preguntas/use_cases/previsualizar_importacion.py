"""Caso de uso: vista previa de una importación de preguntas (`US-MF-01`)."""

from __future__ import annotations

from collections.abc import Sequence
from uuid import UUID

from src.banco_preguntas.entities.importacion_preguntas import (
    AnalisisDeImportacion,
    LecturaDePregunta,
    analizar_importacion,
)
from src.banco_preguntas.entities.ports.pregunta_repository_port import PreguntaRepositoryPort
from src.banco_preguntas.use_cases.verificar_autorizacion_materia import (
    VerificarAutorizacionMateriaService,
)


class PrevisualizarImportacionUseCase:
    """Autoriza al docente y analiza el archivo contra el banco, sin escribir."""

    def __init__(
        self,
        pregunta_repositorio: PreguntaRepositoryPort,
        verificador_autorizacion: VerificarAutorizacionMateriaService,
    ) -> None:
        """Recibe el repositorio de preguntas y el servicio de autorización por materia."""
        self._pregunta_repositorio = pregunta_repositorio
        self._verificador_autorizacion = verificador_autorizacion

    async def execute(
        self,
        banco_id: UUID,
        lecturas: Sequence[LecturaDePregunta],
        docente_id: UUID,
    ) -> AnalisisDeImportacion:
        """Devuelve qué se importaría.

        Levanta `BancoNoExiste`, o `MateriaNoAutorizada` si `docente_id` no tiene ninguna
        Comisión asignada en la materia del banco. La autorización se comprueba también con un
        archivo rechazado (sin lecturas).
        """
        await self._verificador_autorizacion.verificar(banco_id, docente_id)

        activas = await self._pregunta_repositorio.filtrar(banco_id=banco_id)
        return analizar_importacion(lecturas, activas.preguntas)
