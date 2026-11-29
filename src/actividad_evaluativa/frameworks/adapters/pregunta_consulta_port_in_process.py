"""Adaptador de `PreguntaConsultaPort` — llamada in-process a BC Banco de Preguntas.

Mismo criterio de acoplamiento consciente que `materia_consulta_port_in_process.py`. Cuenta las
preguntas activas resolviendo primero el `Banco` de la materia (1:1, INV-BP-01) y reutilizando
`PreguntaRepositoryPort.filtrar()` para el conteo — mismo criterio que `ListarMateriasUseCase`
(`US-2.1.9`), sin ensanchar ese puerto.
"""

from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.actividad_evaluativa.entities.errors import (
    PreguntaNoAsignada,
    RespuestaConFormaInvalida,
)
from src.actividad_evaluativa.entities.ports.pregunta_consulta_port import (
    ContenidoPregunta,
    Correccion,
    DetalleCorreccionPregunta,
    PreguntaConsultaPort,
)
from src.actividad_evaluativa.entities.puntaje_en_vivo import (
    NivelesDePregunta,
    NivelPregunta,
)
from src.banco_preguntas.entities.errors import FormaDeRespuestaInvalida
from src.banco_preguntas.frameworks.repositories.banco_repository import (
    SQLAlchemyBancoRepository,
)
from src.banco_preguntas.frameworks.repositories.pregunta_repository import (
    SQLAlchemyPreguntaRepository,
)


class PreguntaConsultaPortInProcess(PreguntaConsultaPort):
    """Implementa `PreguntaConsultaPort` invocando repositorios de Banco de Preguntas in-process."""

    def __init__(self, session: AsyncSession) -> None:
        """Recibe la sesión async compartida con los repositorios de Banco y Pregunta."""
        self._banco_repositorio = SQLAlchemyBancoRepository(session)
        self._pregunta_repositorio = SQLAlchemyPreguntaRepository(session)

    async def contar_activas_por_materia(
        self, materia_id: UUID, unidad: str | None = None, tema: str | None = None
    ) -> int:
        """Cuenta las preguntas `activa = true` del banco de la materia, filtradas por `unidad`/`tema`.

        Devuelve 0 si la materia no tiene `Banco` asociado — no debería ocurrir en la práctica
        (INV-BP-01, toda `Materia` se crea junto con su `Banco`), pero evita que este puerto le
        exija a su llamador conocer ese invariante interno de Banco de Preguntas.
        """
        banco = await self._banco_repositorio.obtener_por_materia_id(materia_id)
        if banco is None:
            return 0
        resultado = await self._pregunta_repositorio.filtrar(banco.id, unidad=unidad, tema=tema)
        return resultado.total

    async def listar_ids_activas_por_materia(
        self, materia_id: UUID, unidad: str | None = None, tema: str | None = None
    ) -> list[UUID]:
        """Lista los ids de las preguntas `activa = true` del banco de la materia, filtradas por `unidad`/`tema`.

        Lista vacía si la materia no tiene `Banco` asociado — mismo criterio que
        `contar_activas_por_materia`.
        """
        banco = await self._banco_repositorio.obtener_por_materia_id(materia_id)
        if banco is None:
            return []
        resultado = await self._pregunta_repositorio.filtrar(banco.id, unidad=unidad, tema=tema)
        return [pregunta.id for pregunta in resultado.preguntas]

    async def corregir(self, pregunta_id: UUID, contenido: dict[str, Any]) -> Correccion:
        """Pide a la regla de la pregunta vigente que valide `contenido` y lo corrija.

        El adaptador no sabe de qué tipo es la pregunta (`US-12.3.3`); traduce el error de forma
        de Banco al de este contexto. Que la pregunta no exista es defensivo (INV-AE-07 garantiza
        que existía al samplearse): se relanza como `PreguntaNoAsignada` en vez de un error nuevo
        para algo que no debería ocurrir, igual que en los demás métodos.
        """
        pregunta = await self._pregunta_repositorio.obtener_por_id(pregunta_id)
        if pregunta is None:
            raise PreguntaNoAsignada(None, pregunta_id)
        regla = pregunta.regla
        try:
            regla.validar(contenido)
        except FormaDeRespuestaInvalida as exc:
            raise RespuestaConFormaInvalida(str(exc)) from exc
        return Correccion(regla.es_correcta(contenido), regla.clave_de_histograma(contenido))

    async def obtener_detalle_correccion(self, pregunta_id: UUID) -> DetalleCorreccionPregunta:
        """Arma `DetalleCorreccionPregunta` con el texto, la respuesta correcta y las opciones."""
        pregunta = await self._pregunta_repositorio.obtener_por_id(pregunta_id)
        if pregunta is None:
            raise PreguntaNoAsignada(None, pregunta_id)
        return DetalleCorreccionPregunta(
            texto=pregunta.texto,
            contenido_correcto=pregunta.regla.contenido_correcto(),
            opciones=pregunta.regla.textos_de_opciones(),
        )

    async def obtener_contenido(self, pregunta_id: UUID) -> ContenidoPregunta:
        """Arma `ContenidoPregunta` con el texto, las opciones y el tipo, sin la correcta."""
        pregunta = await self._pregunta_repositorio.obtener_por_id(pregunta_id)
        if pregunta is None:
            raise PreguntaNoAsignada(None, pregunta_id)
        return ContenidoPregunta(
            texto=pregunta.texto,
            opciones=pregunta.regla.textos_de_opciones(),
            tipo=pregunta.regla.tipo,
        )

    async def obtener_niveles(self, pregunta_id: UUID) -> NivelesDePregunta:
        """Mapea dificultad e importancia de la `PreguntaPlantilla` vigente a `NivelPregunta`.

        Los enums de Banco comparten el valor textual (`"bajo"`/`"medio"`/`"alto"`) con
        `NivelPregunta`.
        """
        pregunta = await self._pregunta_repositorio.obtener_por_id(pregunta_id)
        if pregunta is None:
            raise PreguntaNoAsignada(None, pregunta_id)
        return NivelesDePregunta(
            dificultad=NivelPregunta(pregunta.dificultad.value),
            importancia=NivelPregunta(pregunta.importancia.value),
        )
