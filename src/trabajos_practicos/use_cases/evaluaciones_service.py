"""Abre la evaluación de un grupo para un docente, con el bloqueo que necesita, y la guarda."""

from __future__ import annotations

from src.trabajos_practicos.entities.evaluacion_abierta import EvaluacionAbierta
from src.trabajos_practicos.entities.evaluacion_de_entrega import EvaluacionDeEntrega
from src.trabajos_practicos.entities.grupos_de_la_comision import GruposDeLaComision
from src.trabajos_practicos.entities.nota_del_grupo import NotaDelGrupo
from src.trabajos_practicos.entities.ports.evaluacion_repository_port import (
    EvaluacionRepositoryPort,
)
from src.trabajos_practicos.use_cases.grupos_service import GruposService
from src.trabajos_practicos.use_cases.pedidos import PedidoDeEvaluacion


class EvaluacionesService:
    """Arma `EvaluacionAbierta`. Para modificar, bloquea el trabajo y después la evaluación."""

    def __init__(self, grupos: GruposService, repositorio: EvaluacionRepositoryPort) -> None:
        """Recibe el servicio de grupos y el repositorio de evaluaciones."""
        self._grupos = grupos
        self._repositorio = repositorio

    async def para_consultar(self, pedido: PedidoDeEvaluacion) -> EvaluacionAbierta:
        """La evaluación, para un docente de la comisión, aunque esté cerrada."""
        abierta = _abrir(pedido, await self._grupos.para_consultar_uno(pedido))
        abierta.evaluacion = await self._repositorio.obtener(pedido.grupo_id, pedido.entrega_id)
        return abierta

    async def para_modificar(self, pedido: PedidoDeEvaluacion) -> EvaluacionAbierta:
        """La evaluación, si a quien la pide le toca y se puede cambiar.

        Otros docentes pueden evaluar a la vez; quien cambie la rúbrica o los grupos espera.
        """
        return await self._bloquear(pedido, await self._grupos.para_evaluar(pedido))

    async def en_exclusiva(self, pedido: PedidoDeEvaluacion) -> EvaluacionAbierta:
        """Como `para_modificar`, pero nadie más toca el trabajo ni sus grupos mientras tanto."""
        return await self._bloquear(pedido, await self._grupos.del_grupo(pedido))

    async def guardar(self, abierta: EvaluacionAbierta) -> None:
        """Guarda la evaluación con su historial, que lleva la nota que quedó."""
        NotaDelGrupo(abierta).asentar()
        await self._repositorio.guardar(abierta.evaluacion)

    async def _bloquear(
        self, pedido: PedidoDeEvaluacion, grupos: GruposDeLaComision
    ) -> EvaluacionAbierta:
        """Comprueba que se pueda modificar antes de bloquear la evaluación."""
        abierta = _abrir(pedido, grupos)
        abierta.exigir_que_pueda_modificar()
        abierta.evaluacion = await self._repositorio.obtener_para_modificar(
            pedido.grupo_id, pedido.entrega_id
        )
        return abierta


def _abrir(pedido: PedidoDeEvaluacion, grupos: GruposDeLaComision) -> EvaluacionAbierta:
    """Busca el grupo y la entrega, con la evaluación vacía; levanta si alguno no existe."""
    grupo, entrega = grupos.grupo(pedido.grupo_id), grupos.trabajo.entrega(pedido.entrega_id)
    return EvaluacionAbierta(grupos, grupo, entrega, EvaluacionDeEntrega(grupo.id, entrega.id))
