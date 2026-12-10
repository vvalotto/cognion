"""Caso de uso: Policy `VerificadorDeVencimientos`, Reglas 1 y 2 (US-3.2.4).

No es un aggregate ni tiene comando/evento propio (`BC-actividad-evaluativa-modelo.md` §6b) —
reutiliza `SuspenderEvaluacionUseCase`/`FinalizarEvaluacionUseCase` con `actor="sistema"` sobre
cada `Evaluacion` que `EvaluacionActivaQueryPort` reporta como no finalizada.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from uuid import UUID

from src.actividad_evaluativa.entities.actividad_evaluativa_periodo_abierto import (
    ActividadEvaluativaPeriodoAbierto,
    esta_terminada,
)
from src.actividad_evaluativa.entities.errors import ConcurrenciaOptimistaError
from src.actividad_evaluativa.entities.evaluacion import EstadoEvaluacion
from src.actividad_evaluativa.entities.eventos_registro import historia
from src.actividad_evaluativa.entities.ports.evaluacion_activa_query_port import (
    EvaluacionActivaQueryPort,
    EvaluacionActivaResumen,
)
from src.actividad_evaluativa.entities.ports.event_store_port import EventStorePort
from src.actividad_evaluativa.entities.vigencia import fue_eliminada
from src.actividad_evaluativa.use_cases.finalizar_evaluacion import FinalizarEvaluacionUseCase
from src.actividad_evaluativa.use_cases.suspender_evaluacion import SuspenderEvaluacionUseCase
from src.shared.entities.ports.reloj import Reloj

AGGREGATE_TYPE_ACTIVIDAD = "ActividadEvaluativaPeriodoAbierto"


@dataclass(frozen=True)
class ResumenVerificacion:
    """Cantidad de `Evaluacion` afectadas por cada regla en una corrida de la Policy."""

    suspendidas: int
    finalizadas: int


class VerificarVencimientosUseCase:
    """Orquesta las Reglas 1 (inactividad) y 2 (vencimiento de período) del Verificador."""

    def __init__(
        self,
        evaluacion_activa_query: EvaluacionActivaQueryPort,
        event_store: EventStorePort,
        suspender_evaluacion: SuspenderEvaluacionUseCase,
        finalizar_evaluacion: FinalizarEvaluacionUseCase,
        umbral_inactividad: timedelta,
        reloj: Reloj,
    ) -> None:
        """Recibe el read model, el event store (para `fecha_cierre`) y los Use Case."""
        self._evaluacion_activa_query = evaluacion_activa_query
        self._event_store = event_store
        self._suspender_evaluacion = suspender_evaluacion
        self._finalizar_evaluacion = finalizar_evaluacion
        self._umbral_inactividad = umbral_inactividad
        self._reloj = reloj

    async def execute(self) -> ResumenVerificacion:
        """Corre las Reglas 1 y 2 sobre toda `Evaluacion` no `Finalizada` en esta pasada.

        Idempotente: una `Evaluacion` que ya cambió de estado por otra vía (otra corrida, o
        acción manual del Estudiante) no produce un segundo evento — los Use Case reutilizados
        lo capturan como no-op cuando `actor="sistema"` (INV-AE-11/12).
        """
        resumen = await self._evaluacion_activa_query.listar_no_finalizadas()
        ahora = self._reloj.ahora()
        cache_terminada: dict[UUID, bool] = {}

        suspendidas = await self._aplicar_regla_inactividad(resumen, ahora)
        finalizadas = await self._aplicar_regla_vencimiento(resumen, ahora, cache_terminada)
        return ResumenVerificacion(suspendidas=suspendidas, finalizadas=finalizadas)

    async def _aplicar_regla_inactividad(
        self, resumen: list[EvaluacionActivaResumen], ahora: datetime
    ) -> int:
        """Regla 1: suspende toda `Evaluacion` `EnCurso` inactiva por más del umbral configurado."""
        contador = 0
        for item in resumen:
            if item.estado is not EstadoEvaluacion.EN_CURSO:
                continue
            if ahora - item.ultima_actividad_en <= self._umbral_inactividad:
                continue
            resultado = await self._suspender_evaluacion.execute(
                item.evaluacion_id, actor="sistema"
            )
            if resultado is not None:
                contador += 1
        return contador

    async def _aplicar_regla_vencimiento(
        self,
        resumen: list[EvaluacionActivaResumen],
        ahora: datetime,
        cache_terminada: dict[UUID, bool],
    ) -> int:
        """Regla 2: finaliza toda `Evaluacion` `EnCurso`/`Suspendida` de una actividad terminada.

        Terminada es vencida o cerrada a mano (`US-RT-03`): recoge lo que un cierre dejó sin
        finalizar. Un choque de concurrencia con una evaluación no corta la pasada (`ACT-DI-10`):
        sigue con la siguiente y la reintenta en la corrida que sigue.
        """
        contador = 0
        for item in resumen:
            if not await self._esta_terminada(item.actividad_id, ahora, cache_terminada):
                continue
            try:
                resultado = await self._finalizar_evaluacion.execute(
                    item.evaluacion_id, actor="sistema"
                )
            except ConcurrenciaOptimistaError:
                continue
            if resultado is not None:
                contador += 1
        return contador

    async def _esta_terminada(
        self, actividad_id: UUID, ahora: datetime, cache_terminada: dict[UUID, bool]
    ) -> bool:
        """Si la actividad terminó (vencida o cerrada a mano), cacheado por corrida.

        Reconstruye el stream completo (`US-3.3.1` agrega `PeriodoDisponibilidadModificado`
        como segundo evento posible): leer solo el primero ignoraría una extensión o acortamiento
        del plazo. Una actividad eliminada (`US-MF-02`) no se finaliza: una evaluación suelta ni
        corta la corrida.
        """
        if actividad_id in cache_terminada:
            return cache_terminada[actividad_id]
        eventos = await self._event_store.load(AGGREGATE_TYPE_ACTIVIDAD, actividad_id)
        sucedido = historia(eventos)
        terminada = not fue_eliminada(sucedido) and esta_terminada(
            ActividadEvaluativaPeriodoAbierto.reconstruir(sucedido), ahora
        )
        cache_terminada[actividad_id] = terminada
        return terminada
