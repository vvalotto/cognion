#!/usr/bin/env python3
"""Mide los reportes de Analytics con historial sembrado (escenario de `ADR-032`, `AQ-03`).

Siembra eventos sintéticos de período abierto, ejecuta cada reporte de una comisión de 60 y falla
si alguno supera el límite. Se miden el caso de uso y sus lecturas de eventos; la nómina y la
autorización del docente son de mentira, y no hay sesiones en vivo en el historial.

Uso (base descartable, **se vacía la tabla `events`**):

    DATABASE_URL=postgresql+asyncpg://.../cognion_test python3 scripts/medir_reportes_analytics.py
"""

from __future__ import annotations

import argparse
import asyncio
import os
import sys
import time
import uuid
from collections.abc import Awaitable, Callable, Iterator
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from sqlalchemy import insert, text  # noqa: E402
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine  # noqa: E402

from src.actividad_evaluativa.frameworks.db.models import EventoModel  # noqa: E402
from src.analytics.entities.ports.comision_consulta_port import (  # noqa: E402
    ComisionConsultaPort,
    ComisionResumen,
    EstudianteResumen,
)
from src.analytics.frameworks.adapters.pregunta_metadato_consulta_port_in_process import (  # noqa: E402
    PreguntaMetadatoConsultaPortInProcess,
)
from src.analytics.frameworks.adapters.sesion_en_vivo_desempeno_consulta_port_in_process import (  # noqa: E402
    SesionEnVivoDesempenoConsultaPortInProcess,
)
from src.analytics.frameworks.dependencies import (  # noqa: E402
    get_evaluacion_desempeno_consulta_port,
)
from src.analytics.use_cases.obtener_completitud_por_actividad import (  # noqa: E402
    ObtenerCompletitudPorActividadUseCase,
)
from src.analytics.use_cases.obtener_desempeno_estudiante import (  # noqa: E402
    ObtenerDesempenoEstudianteUseCase,
)
from src.analytics.use_cases.obtener_desempeno_por_comision import (  # noqa: E402
    ObtenerDesempenoPorComisionUseCase,
)
from src.analytics.use_cases.obtener_evolucion_temporal_comision import (  # noqa: E402
    ObtenerEvolucionTemporalComisionUseCase,
)
from src.analytics.use_cases.obtener_evolucion_temporal_estudiante import (  # noqa: E402
    ObtenerEvolucionTemporalEstudianteUseCase,
)
from src.analytics.use_cases.obtener_ranking_preguntas_falladas import (  # noqa: E402
    ObtenerRankingPreguntasFalladasUseCase,
)
from src.analytics.use_cases.obtener_tasa_error_por_tema import (  # noqa: E402
    ObtenerTasaErrorPorTemaUseCase,
)
from tests.guarda_base import verificar_base_descartable  # noqa: E402

ALUMNOS_POR_COMISION = 60
PREGUNTAS_POR_EVALUACION = 10
MATERIAS = 3


class Comision(ComisionConsultaPort):
    """Una comisión de mentira: la nómina dada y un docente autorizado para todo."""

    def __init__(self, estudiantes: list[uuid.UUID], comision_id: uuid.UUID) -> None:
        """Recibe la nómina que van a ver los reportes."""
        self.estudiantes = estudiantes
        self.comision_id = comision_id

    async def listar_comisiones_por_materia(self, materia_id: uuid.UUID) -> list[ComisionResumen]:
        """La única comisión."""
        return [ComisionResumen(id=self.comision_id, horario="Lunes")]

    async def listar_estudiantes(self, comision_id: uuid.UUID) -> list[EstudianteResumen]:
        """La nómina."""
        return [EstudianteResumen(id=i, nombre="Estudiante") for i in self.estudiantes]

    async def esta_asignado_a_materia(self, docente_id: uuid.UUID, materia_id: uuid.UUID) -> bool:
        """Siempre."""
        return True

    async def esta_asignado_a_comision(self, docente_id: uuid.UUID, comision_id: uuid.UUID) -> bool:
        """Siempre."""
        return True


def _fila(
    tipo: str, agregado: uuid.UUID, numero: int, evento: str, payload: dict[str, Any]
) -> dict[str, Any]:
    return {
        "id": uuid.uuid4(),
        "aggregate_type": tipo,
        "aggregate_id": agregado,
        "sequence_number": numero,
        "event_type": evento,
        "payload": payload,
        "occurred_at": datetime.now(UTC),
        "schema_version": 1,
    }


def historial(
    materia_id: uuid.UUID, estudiantes: list[uuid.UUID], actividades: list[uuid.UUID]
) -> Iterator[dict[str, Any]]:
    """Filas de `events`: cada estudiante inicia, responde y finaliza cada actividad."""
    ahora = datetime.now(UTC)
    for actividad in actividades:
        yield _fila(
            "ActividadEvaluativaPeriodoAbierto",
            actividad,
            1,
            "ActividadEvaluativaCreada",
            {
                "actividad_id": str(actividad),
                "materia_id": str(materia_id),
                "fecha_apertura": (ahora - timedelta(days=30)).isoformat(),
                "fecha_cierre": (ahora + timedelta(days=30)).isoformat(),
                "cantidad_preguntas": PREGUNTAS_POR_EVALUACION,
                "cantidad_intentos_permitidos": 1,
                "titulo": "Actividad",
                "comisiones_ids": [],
                "unidad_tematica": None,
                "tema": None,
                "ocurrido_en": ahora.isoformat(),
            },
        )
        for estudiante in estudiantes:
            yield from _evaluacion(actividad, estudiante, ahora)


def _evaluacion(
    actividad: uuid.UUID, estudiante: uuid.UUID, ahora: datetime
) -> Iterator[dict[str, Any]]:
    evaluacion = uuid.uuid4()
    comun = {"evaluacion_id": str(evaluacion), "ocurrido_en": ahora.isoformat()}
    yield _fila(
        "Evaluacion",
        evaluacion,
        1,
        "EvaluacionIniciada",
        {
            **comun,
            "actividad_id": str(actividad),
            "estudiante_id": str(estudiante),
            "preguntas_asignadas": [],
        },
    )
    for numero in range(PREGUNTAS_POR_EVALUACION):
        yield _fila(
            "Evaluacion",
            evaluacion,
            numero + 2,
            "RespuestaRegistrada",
            {
                **comun,
                "respuesta_id": str(uuid.uuid4()),
                "pregunta_id": str(uuid.uuid4()),
                "numero_intento": 1,
                "contenido": {"opcion_indice": 0},
                "es_correcta": bool(numero % 2),
            },
        )
    yield _fila(
        "Evaluacion",
        evaluacion,
        PREGUNTAS_POR_EVALUACION + 2,
        "EvaluacionFinalizada",
        {**comun, "actor": "estudiante"},
    )


def reportes(
    sesion: AsyncSession,
    comision: Comision,
    materia_id: uuid.UUID,
    actividad_id: uuid.UUID,
) -> dict[str, Callable[[], Awaitable[Any]]]:
    """Los reportes de Analytics, listos para ejecutar sobre `sesion`."""
    eventos = get_evaluacion_desempeno_consulta_port(sesion)
    en_vivo = SesionEnVivoDesempenoConsultaPortInProcess(sesion)
    metadatos = PreguntaMetadatoConsultaPortInProcess(sesion)
    estudiante = comision.estudiantes[0]
    docente = uuid.uuid4()
    comision_id = comision.comision_id
    return {
        "desempeno_por_comision": lambda: ObtenerDesempenoPorComisionUseCase(
            comision, eventos
        ).execute(materia_id, comision_id, docente),
        "evolucion_de_la_comision": lambda: ObtenerEvolucionTemporalComisionUseCase(
            comision, eventos
        ).execute(materia_id, comision_id, docente),
        "evolucion_de_un_estudiante": lambda: ObtenerEvolucionTemporalEstudianteUseCase(
            eventos, comision
        ).execute(estudiante, materia_id, docente),
        "desempeno_de_un_estudiante": lambda: ObtenerDesempenoEstudianteUseCase(
            eventos, en_vivo, comision
        ).execute(estudiante, materia_id, docente),
        "preguntas_falladas": lambda: ObtenerRankingPreguntasFalladasUseCase(
            eventos, comision, metadatos
        ).execute(materia_id, comision_id, docente),
        "error_por_tema": lambda: ObtenerTasaErrorPorTemaUseCase(
            eventos, comision, metadatos
        ).execute(materia_id, comision_id, docente),
        "completitud_de_una_actividad": lambda: ObtenerCompletitudPorActividadUseCase(
            eventos, comision
        ).execute(actividad_id, docente),
    }


async def sembrar(motor: Any, filas: Iterator[dict[str, Any]]) -> None:
    """Inserta las filas por lotes."""
    lote: list[dict[str, Any]] = []
    async with motor.begin() as conexion:
        for fila in filas:
            lote.append(fila)
            if len(lote) == 2000:
                await conexion.execute(insert(EventoModel), lote)
                lote = []
        if lote:
            await conexion.execute(insert(EventoModel), lote)


async def medir(url: str, evaluaciones: int, limite: float, espera: float) -> int:
    """Siembra el historial, mide cada reporte y devuelve cuántos superan el límite."""
    motor = create_async_engine(url)
    async with motor.begin() as conexion:
        await conexion.execute(text("TRUNCATE TABLE events"))
    actividades_por_comision = 10
    comisiones = max(1, evaluaciones // (ALUMNOS_POR_COMISION * actividades_por_comision))
    for numero in range(comisiones):
        materia = uuid.uuid5(uuid.NAMESPACE_OID, f"materia-{numero % MATERIAS}")
        estudiantes = [uuid.uuid4() for _ in range(ALUMNOS_POR_COMISION)]
        actividades = [uuid.uuid4() for _ in range(actividades_por_comision)]
        await sembrar(motor, historial(materia, estudiantes, actividades))
    async with motor.begin() as conexion:
        await conexion.execute(text("ANALYZE events"))
        eventos = (await conexion.execute(text("SELECT count(*) FROM events"))).scalar()
    print(f"{evaluaciones} evaluaciones, {eventos} eventos. Límite: {limite} s")

    comision = Comision(estudiantes, uuid.uuid4())
    fallas = 0
    async with AsyncSession(motor) as sesion:
        nombres = list(reportes(sesion, comision, materia, actividades[0]))
    for nombre in nombres:
        async with AsyncSession(motor) as sesion:
            reporte = reportes(sesion, comision, materia, actividades[0])[nombre]
            inicio = time.perf_counter()
            try:
                await asyncio.wait_for(reporte(), timeout=espera)
                tardo = time.perf_counter() - inicio
                medida = f"{tardo:.2f} s"
            except TimeoutError:
                tardo, medida = espera, f"más de {espera:.0f} s"
        fallas += tardo >= limite
        print(f"  {'FALLA' if tardo >= limite else 'ok':5}  {nombre}: {medida}", flush=True)
    await motor.dispose()
    return fallas


def main(argumentos: list[str] | None = None) -> int:
    """Corre la medición contra `DATABASE_URL`, que tiene que ser una base de prueba."""
    analizador = argparse.ArgumentParser(description="Escenario de los reportes de Analytics.")
    analizador.add_argument("--evaluaciones", type=int, default=10_800)
    analizador.add_argument("--limite", type=float, default=2.0, help="segundos por reporte")
    analizador.add_argument("--espera", type=float, default=60.0, help="corta un reporte lento")
    opciones = analizador.parse_args(argumentos)
    url = os.environ.get("DATABASE_URL", "")
    verificar_base_descartable(url)
    return int(asyncio.run(medir(url, opciones.evaluaciones, opciones.limite, opciones.espera)) > 0)


if __name__ == "__main__":
    sys.exit(main())
