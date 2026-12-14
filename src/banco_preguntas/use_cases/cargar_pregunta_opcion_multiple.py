"""Caso de uso: carga de una pregunta de opción múltiple en el banco de una materia."""

from __future__ import annotations

from uuid import UUID

from src.banco_preguntas.entities.eventos import PreguntaCargada
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.banco_preguntas.entities.opcion import Opcion
from src.banco_preguntas.entities.ports.pregunta_repository_port import PreguntaRepositoryPort
from src.banco_preguntas.entities.pregunta_plantilla import PreguntaPlantillaOpcionMultiple
from src.banco_preguntas.use_cases.verificar_autorizacion_materia import (
    VerificarAutorizacionMateriaService,
)


class CargarPreguntaOpcionMultipleUseCase:
    """Orquesta la carga de una pregunta de opción múltiple (INV-BP-02, INV-BP-03)."""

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
        metadatos: MetadatosPregunta,
        opciones: list[Opcion],
        docente_id: UUID,
    ) -> tuple[PreguntaPlantillaOpcionMultiple, PreguntaCargada]:
        """Valida que el `Banco` exista, crea y persiste la pregunta.

        Levanta `BancoNoExiste`, `OpcionesInvalidas`, `MateriaNoAutorizada` (`docente_id` sin
        ninguna Comisión asignada en la materia del banco, `US-ADJ-57`) o `MateriaDeshabilitada`
        (la materia está dada de baja, `US-RT-10`).
        """
        await self._verificador_autorizacion.verificar_para_cargar(banco_id, docente_id)

        pregunta = PreguntaPlantillaOpcionMultiple.crear(
            banco_id=banco_id,
            metadatos=metadatos,
            opciones=opciones,
        )
        await self._pregunta_repositorio.guardar(pregunta)

        evento = PreguntaCargada(pregunta_id=pregunta.id, banco_id=banco_id)
        return pregunta, evento
