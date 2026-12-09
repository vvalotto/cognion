"""Servicio: una pregunta que una actividad o una sesión necesita no sale de su conjunto (`US-RT-01`).

Una sola regla para la baja y para el cambio de unidad o tema. Una actividad que todavía puede
iniciarse sortea de un conjunto (materia, y unidad y tema si los fija): si la pregunta sale de él y
quedarían menos preguntas activas que las que sortea, la pregunta está en uso. Una sesión en vivo
sin terminar tiene su conjunto fijo: cualquier pregunta que contenga está en uso al darla de baja.
"""

from __future__ import annotations

from collections.abc import Callable

from src.banco_preguntas.entities.errors import BancoNoExiste, PreguntaEnUso
from src.banco_preguntas.entities.ports.banco_repository_port import BancoRepositoryPort
from src.banco_preguntas.entities.ports.pregunta_repository_port import PreguntaRepositoryPort
from src.banco_preguntas.entities.ports.uso_de_preguntas_port import (
    ActividadQueSortea,
    UsoDePreguntasPort,
)
from src.banco_preguntas.entities.pregunta_plantilla import (
    PreguntaPlantillaOpcionMultiple,
    PreguntaPlantillaVerdaderoFalso,
)

Pregunta = PreguntaPlantillaOpcionMultiple | PreguntaPlantillaVerdaderoFalso


def _sortea_de(actividad: ActividadQueSortea, unidad: str, tema: str) -> bool:
    """Indica si el conjunto de la actividad contiene una pregunta con esa unidad y tema."""
    return (actividad.unidad_tematica in (None, unidad)) and (actividad.tema in (None, tema))


def _la_contiene(pregunta: Pregunta) -> Callable[[ActividadQueSortea], bool]:
    """Condición de las actividades cuyo conjunto contiene la pregunta."""
    return lambda actividad: _sortea_de(actividad, pregunta.unidad_tematica, pregunta.tema)


def _la_pierde(pregunta: Pregunta, nuevo: tuple[str, str]) -> Callable[[ActividadQueSortea], bool]:
    """Condición de las actividades cuyo conjunto contiene la pregunta y no el valor nuevo."""
    return lambda actividad: (
        _sortea_de(actividad, pregunta.unidad_tematica, pregunta.tema)
        and not _sortea_de(actividad, *nuevo)
    )


def _cambia_de_conjunto(pregunta: Pregunta, nuevo: tuple[str, str]) -> bool:
    """Indica si la unidad o el tema nuevos difieren de los de la pregunta."""
    return nuevo != (pregunta.unidad_tematica, pregunta.tema)


def _donde(actividad: ActividadQueSortea) -> str:
    """Describe de dónde sortea la actividad, para el mensaje."""
    if actividad.tema is not None:
        return f" del tema {actividad.tema}"
    if actividad.unidad_tematica is not None:
        return f" de la unidad {actividad.unidad_tematica}"
    return ""


class VerificarPreguntaEnUsoService:
    """Levanta `PreguntaEnUso` si sacar la pregunta de su conjunto deja algo sin poder funcionar."""

    def __init__(
        self,
        uso: UsoDePreguntasPort,
        pregunta_repositorio: PreguntaRepositoryPort,
        banco_repositorio: BancoRepositoryPort,
    ) -> None:
        """Recibe el puerto de uso y los repositorios de preguntas y bancos."""
        self._uso = uso
        self._pregunta_repositorio = pregunta_repositorio
        self._banco_repositorio = banco_repositorio

    async def verificar_baja(self, pregunta: Pregunta) -> None:
        """La pregunta sale de todos los conjuntos que la contienen y de las sesiones sin terminar."""
        motivos = await self._motivos_en_actividades(pregunta, _la_contiene(pregunta))
        for sesion in await self._uso.sesiones_sin_terminar_con(pregunta.id):
            motivos.append(
                f"está en la sesión en vivo creada el {sesion.creada_en:%d/%m/%Y} "
                "que todavía no terminó"
            )
        if motivos:
            raise PreguntaEnUso(pregunta.id, motivos)

    async def verificar_cambio_de_conjunto(
        self, pregunta: Pregunta, unidad_tematica: str, tema: str
    ) -> None:
        """Al cambiar unidad o tema, la pregunta sale de los conjuntos del valor viejo.

        Solo cuentan los que no contienen el valor nuevo. Si no cambian, no se consulta nada: la
        versión nueva reemplaza a la anterior en el mismo conjunto. Las sesiones no importan: su
        conjunto es fijo y la versión anterior sigue leyéndose.
        """
        nuevo = (unidad_tematica, tema)
        if not _cambia_de_conjunto(pregunta, nuevo):
            return
        motivos = await self._motivos_en_actividades(pregunta, _la_pierde(pregunta, nuevo))
        if motivos:
            raise PreguntaEnUso(pregunta.id, motivos)

    async def _motivos_en_actividades(
        self, pregunta: Pregunta, sale_de: Callable[[ActividadQueSortea], bool]
    ) -> list[str]:
        """Una frase por cada actividad que quedaría con menos preguntas de las que sortea."""
        banco = await self._banco_repositorio.obtener_por_id(pregunta.banco_id)
        if banco is None:
            raise BancoNoExiste(pregunta.banco_id)
        motivos: list[str] = []
        for actividad in await self._uso.actividades_que_pueden_iniciarse(banco.materia_id):
            if not sale_de(actividad):
                continue
            conjunto = await self._pregunta_repositorio.filtrar(
                pregunta.banco_id, unidad=actividad.unidad_tematica, tema=actividad.tema
            )
            quedarian = conjunto.total - 1
            if quedarian < actividad.cantidad_preguntas:
                motivos.append(
                    f"la actividad «{actividad.titulo}» sortea {actividad.cantidad_preguntas} "
                    f"preguntas{_donde(actividad)} y quedarían {quedarian}"
                )
        return motivos
