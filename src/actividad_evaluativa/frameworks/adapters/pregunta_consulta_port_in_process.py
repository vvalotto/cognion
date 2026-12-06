"""Adaptador de `PreguntaConsultaPort` — llamada in-process a BC Banco de Preguntas.

Usa solo la interfaz pública de Banco (`ADR-033`, `US-12.4.1`), que recibe ya armada, y traduce
lo que devuelve al vocabulario de este contexto: lo que no existe es `PreguntaNoAsignada` y la
forma inválida es `RespuestaConFormaInvalida`.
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
from src.banco_preguntas.publico import PreguntasDeBanco, RespuestaNoCorregible


class PreguntaConsultaPortInProcess(PreguntaConsultaPort):
    """Implementa `PreguntaConsultaPort` sobre la interfaz pública de Banco de Preguntas."""

    def __init__(self, preguntas: PreguntasDeBanco) -> None:
        """Recibe la interfaz de preguntas de Banco."""
        self._preguntas = preguntas

    async def contar_activas_por_materia(
        self, materia_id: UUID, unidad: str | None = None, tema: str | None = None
    ) -> int:
        """Cuenta las preguntas activas de la materia, filtradas por `unidad`/`tema`."""
        return await self._preguntas.contar_activas(materia_id, unidad, tema)

    async def listar_ids_activas_por_materia(
        self, materia_id: UUID, unidad: str | None = None, tema: str | None = None
    ) -> list[UUID]:
        """Lista los ids de las preguntas activas de la materia, filtradas por `unidad`/`tema`."""
        return await self._preguntas.listar_ids_activas(materia_id, unidad, tema)

    async def corregir(self, pregunta_id: UUID, contenido: dict[str, Any]) -> Correccion:
        """Pide a Banco que valide la forma de `contenido` y lo corrija.

        El adaptador no sabe de qué tipo es la pregunta (`US-12.3.3`). Que la pregunta no exista
        es defensivo (INV-AE-07 garantiza que existía al samplearse): se informa como
        `PreguntaNoAsignada` en vez de un error nuevo, igual que en los demás métodos.
        """
        try:
            correccion = await self._preguntas.corregir(pregunta_id, contenido)
        except RespuestaNoCorregible as exc:
            raise RespuestaConFormaInvalida(str(exc)) from exc
        if correccion is None:
            raise PreguntaNoAsignada(None, pregunta_id)
        return Correccion(correccion.es_correcta, correccion.clave_de_histograma)

    async def obtener_detalle_correccion(self, pregunta_id: UUID) -> DetalleCorreccionPregunta:
        """Arma `DetalleCorreccionPregunta` con el texto, la respuesta correcta y las opciones."""
        detalle = await self._preguntas.detalle_de_correccion(pregunta_id)
        if detalle is None:
            raise PreguntaNoAsignada(None, pregunta_id)
        return DetalleCorreccionPregunta(
            texto=detalle.texto,
            contenido_correcto=detalle.contenido_correcto,
            opciones=detalle.opciones,
            como_texto=detalle.como_texto,
        )

    async def obtener_contenido(self, pregunta_id: UUID) -> ContenidoPregunta:
        """Arma `ContenidoPregunta` con el texto, las opciones y el tipo, sin la correcta."""
        contenido = await self._preguntas.contenido(pregunta_id)
        if contenido is None:
            raise PreguntaNoAsignada(None, pregunta_id)
        return ContenidoPregunta(
            texto=contenido.texto, opciones=contenido.opciones, tipo=contenido.tipo
        )

    async def obtener_niveles(self, pregunta_id: UUID) -> NivelesDePregunta:
        """Dificultad e importancia vigentes, como `NivelPregunta`."""
        niveles = await self._preguntas.niveles(pregunta_id)
        if niveles is None:
            raise PreguntaNoAsignada(None, pregunta_id)
        return NivelesDePregunta(
            dificultad=NivelPregunta(niveles.dificultad),
            importancia=NivelPregunta(niveles.importancia),
        )


def crear_adaptador_de_preguntas(session: AsyncSession) -> PreguntaConsultaPortInProcess:
    """Arma el adaptador con la interfaz de Banco sobre `session`."""
    return PreguntaConsultaPortInProcess(PreguntasDeBanco(session))
