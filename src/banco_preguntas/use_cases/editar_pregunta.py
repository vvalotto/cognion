"""Caso de uso: edición de una pregunta existente del banco."""

from __future__ import annotations

from uuid import UUID

from src.banco_preguntas.entities.errors import PreguntaNoExiste
from src.banco_preguntas.entities.eventos import PreguntaEditada
from src.banco_preguntas.entities.metadatos_pregunta import MetadatosPregunta
from src.banco_preguntas.entities.opcion import Opcion
from src.banco_preguntas.entities.ports.pregunta_repository_port import PreguntaRepositoryPort
from src.banco_preguntas.entities.pregunta_plantilla import (
    PreguntaPlantillaOpcionMultiple,
    PreguntaPlantillaVerdaderoFalso,
)
from src.banco_preguntas.use_cases.verificar_autorizacion_materia import (
    VerificarAutorizacionMateriaService,
)
from src.banco_preguntas.use_cases.verificar_pregunta_en_uso import VerificarPreguntaEnUsoService


class EditarPreguntaUseCase:
    """Orquesta la edición de una pregunta, que crea su versión siguiente (`US-RT-01`)."""

    def __init__(
        self,
        pregunta_repositorio: PreguntaRepositoryPort,
        verificador_autorizacion: VerificarAutorizacionMateriaService,
        verificador_uso: VerificarPreguntaEnUsoService,
    ) -> None:
        """Recibe el repositorio, el servicio de autorización por materia y el de uso."""
        self._pregunta_repositorio = pregunta_repositorio
        self._verificador_autorizacion = verificador_autorizacion
        self._verificador_uso = verificador_uso

    async def execute(
        self,
        pregunta_id: UUID,
        metadatos: MetadatosPregunta,
        opciones: list[Opcion] | None = None,
        respuesta_correcta: bool | None = None,
        docente_id: UUID | None = None,
    ) -> tuple[PreguntaPlantillaOpcionMultiple | PreguntaPlantillaVerdaderoFalso, PreguntaEditada]:
        """Crea la versión siguiente de la pregunta y deja la anterior inactiva.

        La anterior no se modifica: lo ya respondido se sigue leyendo como el estudiante lo vio.
        Si nada cambia, devuelve la misma pregunta y no guarda nada. Levanta `PreguntaNoExiste`,
        `PreguntaInactiva` (también si otra edición se adelantó), `OpcionesInvalidas` (propagada
        desde la entidad), `PreguntaEnUso` (cambiar unidad o tema dejaría a una actividad sin
        preguntas suficientes) o `MateriaNoAutorizada` (`docente_id` sin ninguna Comisión asignada
        en la materia del banco de la pregunta, `US-ADJ-57`).
        """
        pregunta = await self._pregunta_repositorio.obtener_por_id(pregunta_id)
        if pregunta is None:
            raise PreguntaNoExiste(pregunta_id)

        await self._verificador_autorizacion.verificar(pregunta.banco_id, docente_id)

        nueva = _version_siguiente(pregunta, metadatos, opciones, respuesta_correcta)
        if nueva is pregunta:
            return pregunta, PreguntaEditada(pregunta_id=pregunta.id, banco_id=pregunta.banco_id)

        await self._verificador_uso.verificar_cambio_de_conjunto(
            pregunta, metadatos.unidad_tematica, metadatos.tema
        )
        await self._pregunta_repositorio.reemplazar(pregunta, nueva)
        pregunta.activa = False

        evento = PreguntaEditada(
            pregunta_id=nueva.id, banco_id=nueva.banco_id, version_anterior_id=pregunta.id
        )
        return nueva, evento


def _version_siguiente(
    pregunta: PreguntaPlantillaOpcionMultiple | PreguntaPlantillaVerdaderoFalso,
    metadatos: MetadatosPregunta,
    opciones: list[Opcion] | None,
    respuesta: bool | None,
) -> PreguntaPlantillaOpcionMultiple | PreguntaPlantillaVerdaderoFalso:
    """La versión siguiente según el tipo de la pregunta (la misma si nada cambia)."""
    if isinstance(pregunta, PreguntaPlantillaOpcionMultiple):
        return pregunta.nueva_version(metadatos=metadatos, opciones=opciones or [])
    return pregunta.nueva_version(metadatos=metadatos, respuesta_correcta=bool(respuesta))
