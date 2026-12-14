"""Caso de uso: filtrado del banco de preguntas de una materia por metadatos."""

from __future__ import annotations

from uuid import UUID

from src.banco_preguntas.entities.ports.pregunta_repository_port import PreguntaRepositoryPort
from src.banco_preguntas.entities.resultado_paginado_preguntas import (
    ResultadoPaginadoPreguntas,
)
from src.banco_preguntas.use_cases.verificar_autorizacion_materia import (
    VerificarAutorizacionMateriaService,
)


class FiltrarBancoUseCase:
    """Orquesta la consulta de preguntas activas de un banco por combinaciones de metadatos."""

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
        unidad: str | None = None,
        tema: str | None = None,
        dificultad: str | None = None,
        importancia: str | None = None,
        pagina: int | None = None,
        tamanio_pagina: int | None = None,
        *,
        docente_id: UUID,
    ) -> ResultadoPaginadoPreguntas:
        """Valida que el `Banco` exista y devuelve las preguntas activas que matchean los filtros.

        Levanta `BancoNoExiste` si el banco no existe, o `MateriaNoAutorizada` (`docente_id`
        sin ninguna Comisión asignada en la materia del banco, `US-ADJ-57`). Los filtros
        omitidos (`None`) no restringen el resultado — un banco sin preguntas cargadas
        devuelve lista vacía. `pagina`/`tamanio_pagina` son opt-in (US-ADJ-03) — ver
        `PreguntaRepositoryPort.filtrar`.
        """
        await self._verificador_autorizacion.verificar(banco_id, docente_id)

        return await self._pregunta_repositorio.filtrar(
            banco_id=banco_id,
            unidad=unidad,
            tema=tema,
            dificultad=dificultad,
            importancia=importancia,
            pagina=pagina,
            tamanio_pagina=tamanio_pagina,
        )
