"""Caso de uso: importación de preguntas al banco (`US-MF-01`)."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from uuid import UUID

from src.banco_preguntas.entities.errors import ImportacionInvalida
from src.banco_preguntas.entities.importacion_preguntas import LecturaDePregunta
from src.banco_preguntas.entities.ports.pregunta_repository_port import PreguntaRepositoryPort
from src.banco_preguntas.use_cases.previsualizar_importacion import (
    PrevisualizarImportacionUseCase,
)
from src.banco_preguntas.use_cases.verificar_autorizacion_materia import (
    VerificarAutorizacionMateriaService,
)


@dataclass(frozen=True)
class ResultadoImportacion:
    """Cuántas preguntas se agregaron y omitieron, y cuántas activas quedaron."""

    agregadas: int
    omitidas: int
    total_activas: int


class ImportarPreguntasUseCase:
    """Repite el análisis de la vista previa y guarda las preguntas nuevas.

    Todo o nada: la unidad de trabajo del request confirma al terminar bien (`ADR-028`).
    """

    def __init__(
        self,
        previsualizar: PrevisualizarImportacionUseCase,
        pregunta_repositorio: PreguntaRepositoryPort,
        verificador_autorizacion: VerificarAutorizacionMateriaService,
    ) -> None:
        """Recibe la vista previa, el repositorio de preguntas y el servicio de autorización."""
        self._previsualizar = previsualizar
        self._pregunta_repositorio = pregunta_repositorio
        self._verificador_autorizacion = verificador_autorizacion

    async def execute(
        self,
        banco_id: UUID,
        lecturas: Sequence[LecturaDePregunta],
        motivo_de_rechazo: str | None = None,
        *,
        docente_id: UUID,
    ) -> ResultadoImportacion:
        """Importa las preguntas nuevas del archivo.

        Además de los errores de la vista previa, levanta `ImportacionInvalida` si el archivo
        fue rechazado o alguna pregunta tiene errores; en ese caso no guarda nada.
        """
        await self._verificador_autorizacion.verificar_para_cargar(banco_id, docente_id)
        analisis = await self._previsualizar.execute(banco_id, lecturas, docente_id)
        if motivo_de_rechazo is not None:
            raise ImportacionInvalida(motivo_de_rechazo)
        if analisis.errores:
            raise ImportacionInvalida("El archivo tiene preguntas con errores.")

        for pregunta in analisis.a_importar:
            await self._pregunta_repositorio.guardar(pregunta.crear_plantilla(banco_id))

        agregadas = len(analisis.a_importar)
        return ResultadoImportacion(
            agregadas=agregadas,
            omitidas=len(analisis.duplicadas),
            total_activas=analisis.activas_en_banco + agregadas,
        )
