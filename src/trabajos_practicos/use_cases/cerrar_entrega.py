"""Casos de uso para revisar la nota de un grupo, cerrarla y reabrirla (`RF-31`)."""

from __future__ import annotations

from src.trabajos_practicos.entities.nota_del_grupo import NotaDelGrupo
from src.trabajos_practicos.entities.notas import grupos_a_los_que_cuenta
from src.trabajos_practicos.entities.ports.evaluacion_repository_port import (
    EvaluacionRepositoryPort,
)
from src.trabajos_practicos.entities.ports.participantes_port import ParticipantesPort
from src.trabajos_practicos.entities.revision import Revision
from src.trabajos_practicos.use_cases.evaluaciones_service import EvaluacionesService
from src.trabajos_practicos.use_cases.guarda_de_nota_final import GuardaDeNotaFinal
from src.trabajos_practicos.use_cases.pedidos import PedidoDeCierre, PedidoDeEvaluacion


class ConsultarRevisionUseCase:
    """La nota de un grupo, con lo que puso cada docente y el historial."""

    def __init__(
        self,
        evaluaciones: EvaluacionesService,
        repositorio: EvaluacionRepositoryPort,
        participantes: ParticipantesPort,
    ) -> None:
        """Recibe el servicio y el repositorio de evaluaciones, y la consulta de participantes."""
        self._evaluaciones = evaluaciones
        self._repositorio = repositorio
        self._participantes = participantes

    async def execute(self, pedido: PedidoDeEvaluacion) -> Revision:
        """La revisión, para cualquier docente de la comisión; qué ve lo decide el presenter."""
        abierta = await self._evaluaciones.para_consultar(pedido)
        historial = await self._repositorio.historial(pedido.grupo_id, pedido.entrega_id)
        revision = Revision(abierta, historial, {})
        revision.nombres.update(await self._participantes.nombres(revision.cuentas()))
        return revision


class CerrarEntregaUseCase:
    """Da por buena la nota de un grupo: recién ahí la ve."""

    def __init__(self, evaluaciones: EvaluacionesService) -> None:
        """Recibe el servicio de evaluaciones."""
        self._evaluaciones = evaluaciones

    async def execute(self, pedido: PedidoDeCierre) -> None:
        """Cierra; levanta `NotaCambiada` si la nota ya no es la que se vio."""
        abierta = await self._evaluaciones.en_exclusiva(pedido)
        NotaDelGrupo(abierta).cerrar(pedido.nota_vista())
        await self._evaluaciones.guardar(abierta)


class ReabrirEntregaUseCase:
    """Permite volver a corregir; el grupo deja de ver la nota."""

    def __init__(
        self,
        evaluaciones: EvaluacionesService,
        repositorio: EvaluacionRepositoryPort,
        guarda: GuardaDeNotaFinal,
    ) -> None:
        """Recibe el servicio y el repositorio de evaluaciones, y la guarda de las finales."""
        self._evaluaciones = evaluaciones
        self._repositorio = repositorio
        self._guarda = guarda

    async def execute(self, pedido: PedidoDeEvaluacion) -> None:
        """Reabre; levanta `EntregaNoCerrada` si no estaba cerrada.

        Levanta `NotaFinalCerrada` si le cuenta a alguien cuyo grupo ya la tiene (INV-TP-19).
        """
        abierta = await self._evaluaciones.en_exclusiva(pedido)
        NotaDelGrupo(abierta).reabrir()
        todos, trabajo = abierta.grupos.grupos, abierta.grupos.trabajo
        evaluaciones = await self._repositorio.listar([g.id for g in todos], pedido.entrega_id)
        await self._guarda.exigir_abiertas(
            trabajo.id,
            grupos_a_los_que_cuenta(pedido.grupo_id, evaluaciones.values(), todos),
        )
        await self._evaluaciones.guardar(abierta)
