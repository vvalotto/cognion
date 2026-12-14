"""Interfaz pública de Banco de Preguntas (`ADR-033`, `US-12.4.1`).

Lo único de este contexto que otros pueden importar. Recibe la sesión, arma por dentro lo que
necesita y entrega solo tipos propios: cambiar entidades o repositorios de Banco no obliga a
cambiar a quien consulta mientras esta interfaz se mantenga. Un dato que no existe se devuelve
como `None`; qué significa lo decide el consumidor.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.banco_preguntas.entities.errors import FormaDeRespuestaInvalida
from src.banco_preguntas.frameworks.repositories.banco_repository import SQLAlchemyBancoRepository
from src.banco_preguntas.frameworks.repositories.materia_repository import (
    SQLAlchemyMateriaRepository,
)
from src.banco_preguntas.frameworks.repositories.pregunta_repository import (
    SQLAlchemyPreguntaRepository,
)
from src.shared.entities.errors import ReglaViolada


@dataclass(frozen=True)
class MateriaPublicada:
    """Una materia: identificador, nombre y si sigue activa (una dada de baja no admite crear)."""

    id: UUID
    nombre: str
    activa: bool = True


@dataclass(frozen=True)
class ContenidoPublicado:
    """Lo que se muestra de una pregunta, sin decir cuál es la correcta.

    `opciones` es `None` si el tipo no tiene lista de opciones.
    """

    texto: str
    opciones: list[str] | None
    tipo: str


@dataclass(frozen=True)
class DetallePublicado:
    """La pregunta con su respuesta correcta, para la corrección.

    `como_texto` dice, para una respuesta de esta pregunta, qué texto mostrar (la opción elegida,
    «Verdadero»...): quien la muestra no conoce las claves del contenido.
    """

    texto: str
    contenido_correcto: dict[str, Any]
    opciones: list[str] | None
    como_texto: Callable[[dict[str, Any]], str] | None = None


@dataclass(frozen=True)
class NivelesPublicados:
    """Dificultad e importancia, como texto (`"bajo"`, `"medio"` o `"alto"`)."""

    dificultad: str
    importancia: str


@dataclass(frozen=True)
class CorreccionPublicada:
    """Resultado de corregir una respuesta."""

    es_correcta: bool
    clave_de_histograma: str


class RespuestaNoCorregible(ReglaViolada):
    """La respuesta no tiene la forma que pide el tipo de la pregunta."""


class MateriasDeBanco:
    """Consultas sobre las materias."""

    def __init__(self, session: AsyncSession) -> None:
        """Usa la sesión del consumidor."""
        self._materias = SQLAlchemyMateriaRepository(session)

    async def obtener(self, materia_id: UUID) -> MateriaPublicada | None:
        """La materia, o `None` si no existe."""
        materia = await self._materias.obtener_por_id(materia_id)
        return (
            None
            if materia is None
            else MateriaPublicada(materia.id, materia.nombre, materia.activa)
        )

    async def listar(self) -> list[MateriaPublicada]:
        """Todas las materias."""
        return [MateriaPublicada(m.id, m.nombre, m.activa) for m in await self._materias.listar()]


class PreguntasDeBanco:
    """Consultas y corrección sobre las preguntas."""

    def __init__(self, session: AsyncSession) -> None:
        """Usa la sesión del consumidor."""
        self._bancos = SQLAlchemyBancoRepository(session)
        self._preguntas = SQLAlchemyPreguntaRepository(session)

    async def contar_activas(
        self, materia_id: UUID, unidad: str | None = None, tema: str | None = None
    ) -> int:
        """Preguntas activas de la materia, filtradas; 0 si la materia no tiene banco."""
        banco = await self._bancos.obtener_por_materia_id(materia_id)
        if banco is None:
            return 0
        return (await self._preguntas.filtrar(banco.id, unidad=unidad, tema=tema)).total

    async def listar_ids_activas(
        self, materia_id: UUID, unidad: str | None = None, tema: str | None = None
    ) -> list[UUID]:
        """Sus identificadores, en orden de creación; lista vacía si no hay banco."""
        banco = await self._bancos.obtener_por_materia_id(materia_id)
        if banco is None:
            return []
        resultado = await self._preguntas.filtrar(banco.id, unidad=unidad, tema=tema)
        return [pregunta.id for pregunta in resultado.preguntas]

    async def contenido(self, pregunta_id: UUID) -> ContenidoPublicado | None:
        """Texto, opciones y tipo."""
        pregunta = await self._preguntas.obtener_por_id(pregunta_id)
        if pregunta is None:
            return None
        return ContenidoPublicado(
            pregunta.texto, pregunta.regla.textos_de_opciones(), pregunta.regla.tipo
        )

    async def detalle_de_correccion(self, pregunta_id: UUID) -> DetallePublicado | None:
        """Texto, respuesta correcta y opciones."""
        pregunta = await self._preguntas.obtener_por_id(pregunta_id)
        if pregunta is None:
            return None
        return DetallePublicado(
            pregunta.texto,
            pregunta.regla.contenido_correcto(),
            pregunta.regla.textos_de_opciones(),
            pregunta.regla.texto_de_respuesta,
        )

    async def niveles(self, pregunta_id: UUID) -> NivelesPublicados | None:
        """Dificultad e importancia."""
        pregunta = await self._preguntas.obtener_por_id(pregunta_id)
        if pregunta is None:
            return None
        return NivelesPublicados(pregunta.dificultad.value, pregunta.importancia.value)

    async def corregir(
        self, pregunta_id: UUID, contenido: dict[str, Any]
    ) -> CorreccionPublicada | None:
        """Valida la forma con la regla de la pregunta vigente y corrige.

        Levanta `RespuestaNoCorregible` si la forma no es la de su tipo.
        """
        pregunta = await self._preguntas.obtener_por_id(pregunta_id)
        if pregunta is None:
            return None
        regla = pregunta.regla
        try:
            regla.validar(contenido)
        except FormaDeRespuestaInvalida as exc:
            raise RespuestaNoCorregible(str(exc)) from exc
        return CorreccionPublicada(
            regla.es_correcta(contenido), regla.clave_de_histograma(contenido)
        )
