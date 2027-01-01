"""Abre la evaluación final de un grupo para un docente, con el bloqueo que necesita."""

from __future__ import annotations

from dataclasses import replace

from src.trabajos_practicos.entities.docente_de_final import DocenteDeFinal
from src.trabajos_practicos.entities.entregas_de_la_comision import EntregasDeLaComision
from src.trabajos_practicos.entities.evaluacion_final import EvaluacionFinal
from src.trabajos_practicos.entities.final_del_grupo import FinalDelGrupo
from src.trabajos_practicos.entities.grupos_de_la_comision import GruposDeLaComision
from src.trabajos_practicos.entities.ports.final_repository_port import FinalRepositoryPort
from src.trabajos_practicos.entities.ports.todas_las_evaluaciones_port import (
    TodasLasEvaluacionesPort,
)
from src.trabajos_practicos.entities.resumen import ResumenDeLaComision
from src.trabajos_practicos.entities.trabajo_practico import Entrega
from src.trabajos_practicos.use_cases.grupos_service import GruposService
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoEnComision,
    PedidoSobreGrupo,
)


class FinalesService:
    """Arma `FinalDelGrupo`. Para modificar, bloquea el trabajo y después la evaluación final."""

    def __init__(
        self,
        grupos: GruposService,
        evaluaciones: TodasLasEvaluacionesPort,
        finales: FinalRepositoryPort,
    ) -> None:
        """Recibe el servicio de grupos y los repositorios de evaluaciones."""
        self._grupos = grupos
        self._evaluaciones = evaluaciones
        self._finales = finales

    async def para_consultar(self, pedido: PedidoSobreGrupo) -> FinalDelGrupo:
        """La de un grupo, para un docente de la comisión, aunque esté cerrada."""
        grupos = await self._grupos.para_consultar_uno(pedido)
        finales = await self.de_la_comision(grupos)
        return next(final for final in finales if final.grupo.id == pedido.grupo_id)

    async def resumen(self, pedido: PedidoEnComision) -> ResumenDeLaComision:
        """Todo lo evaluado en la comisión, para un docente de ella, aunque esté cerrada."""
        grupos = await self._grupos.para_consultar(pedido)
        vigentes = {entrega.id: entrega.nombre for entrega in _vigentes(grupos)}
        return ResumenDeLaComision(grupos, await self.de_la_comision(grupos), vigentes)

    async def para_modificar(self, pedido: PedidoSobreGrupo) -> FinalDelGrupo:
        """La de un grupo, si a quien la pide le toca y no está cerrada.

        Otros docentes pueden evaluar a la vez; quien cierre la nota final espera.
        """
        final = await self._bloquear(pedido, await self._grupos.para_evaluar(pedido))
        DocenteDeFinal(final).exigir_que_pueda_modificar()
        return final

    async def en_exclusiva(self, pedido: PedidoSobreGrupo) -> FinalDelGrupo:
        """La de un grupo, sin que nadie más toque el trabajo, sus grupos ni sus entregas."""
        return await self._bloquear(pedido, await self._grupos.del_grupo(pedido))

    async def guardar(self, final: FinalDelGrupo) -> None:
        """Guarda la evaluación final con su historial."""
        await self._finales.guardar(final.evaluacion)

    async def de_la_comision(self, grupos: GruposDeLaComision) -> list[FinalDelGrupo]:
        """Las de esos grupos, con las entregas de toda la comisión."""
        entregas, finales = await self._entregas(grupos), await self._finales.listar(grupos.ids())
        return [FinalDelGrupo(grupos, g, entregas, finales[g.id]) for g in grupos.grupos]

    async def _bloquear(
        self, pedido: PedidoSobreGrupo, grupos: GruposDeLaComision
    ) -> FinalDelGrupo:
        """Comprueba que le toque a quien la pide antes de bloquear su fila."""
        grupo = grupos.grupo(pedido.grupo_id)
        final = FinalDelGrupo(
            grupos, grupo, await self._entregas(grupos), EvaluacionFinal(grupo.id)
        )
        DocenteDeFinal(final).exigir_que_le_toque()
        return replace(final, evaluacion=await self._finales.obtener_para_modificar(grupo.id))

    async def _entregas(self, grupos: GruposDeLaComision) -> EntregasDeLaComision:
        """Lo evaluado en la comisión; un estudiante puede traer notas de otro grupo."""
        evaluaciones = await self._evaluaciones.de_los_grupos(grupos.ids())
        return EntregasDeLaComision(_vigentes(grupos), evaluaciones)


def _vigentes(grupos: GruposDeLaComision) -> list[Entrega]:
    """Las entregas del trabajo que no se anularon en la comisión."""
    return grupos.trabajo.vigentes_en(grupos.comision_id)
