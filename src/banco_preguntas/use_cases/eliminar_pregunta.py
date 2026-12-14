"""Caso de uso: eliminación (baja lógica) de una pregunta existente del banco."""

from __future__ import annotations

from uuid import UUID

from src.banco_preguntas.entities.errors import PreguntaNoExiste
from src.banco_preguntas.entities.eventos import PreguntaEliminada
from src.banco_preguntas.entities.ports.pregunta_repository_port import PreguntaRepositoryPort
from src.banco_preguntas.entities.pregunta_plantilla import (
    PreguntaPlantillaOpcionMultiple,
    PreguntaPlantillaVerdaderoFalso,
)
from src.banco_preguntas.use_cases.verificar_autorizacion_materia import (
    VerificarAutorizacionMateriaService,
)
from src.banco_preguntas.use_cases.verificar_pregunta_en_uso import VerificarPreguntaEnUsoService


class EliminarPreguntaUseCase:
    """Orquesta la baja lógica de una pregunta."""

    def __init__(
        self,
        pregunta_repositorio: PreguntaRepositoryPort,
        verificador_autorizacion: VerificarAutorizacionMateriaService,
        verificador_uso: VerificarPreguntaEnUsoService,
    ) -> None:
        """Recibe el repositorio de preguntas, el servicio de autorización y el de uso."""
        self._pregunta_repositorio = pregunta_repositorio
        self._verificador_autorizacion = verificador_autorizacion
        self._verificador_uso = verificador_uso

    async def execute(
        self, pregunta_id: UUID, docente_id: UUID
    ) -> tuple[
        PreguntaPlantillaOpcionMultiple | PreguntaPlantillaVerdaderoFalso, PreguntaEliminada
    ]:
        """Marca la pregunta como inactiva y persiste el cambio.

        Levanta `PreguntaNoExiste` si la pregunta no existe, `PreguntaYaEliminada` (propagada
        desde la entidad) si ya estaba inactiva, o `MateriaNoAutorizada` (`docente_id` sin
        ninguna Comisión asignada en la materia del banco de la pregunta, `US-ADJ-57`) o
        `PreguntaEnUso` (una actividad que todavía puede iniciarse o una sesión en vivo sin
        terminar la necesita, `US-RT-01`).
        """
        pregunta = await self._pregunta_repositorio.obtener_por_id(pregunta_id)
        if pregunta is None:
            raise PreguntaNoExiste(pregunta_id)

        await self._verificador_autorizacion.verificar(pregunta.banco_id, docente_id)

        await self._verificador_uso.verificar_baja(pregunta)
        pregunta.eliminar()

        await self._pregunta_repositorio.actualizar(pregunta)

        evento = PreguntaEliminada(pregunta_id=pregunta.id, banco_id=pregunta.banco_id)
        return pregunta, evento
