"""Controllers de la nota final de un grupo."""

from __future__ import annotations

from src.trabajos_practicos.interface_adapters.presenters.final_presenter import (
    FinalSalida,
    GrupoDelTableroFinalSalida,
    presentar_final,
    presentar_tablero_final,
)
from src.trabajos_practicos.use_cases.cerrar_final import (
    CerrarFinalUseCase,
    ConsultarFinalUseCase,
    ConsultarTableroFinalUseCase,
    ReabrirFinalUseCase,
)
from src.trabajos_practicos.use_cases.evaluar_final import (
    EvaluarMaterialUseCase,
    MarcarAusenciaUseCase,
    PonerOralUseCase,
)
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoDeAusencia,
    PedidoDeCierreFinal,
    PedidoDeMaterial,
    PedidoDeOral,
    PedidoEnComision,
    PedidoSobreGrupo,
)


class FinalController:
    """Consulta, cierra y reabre; devuelve la evaluación final como quedó."""

    def __init__(
        self,
        consultar: ConsultarFinalUseCase,
        tablero: ConsultarTableroFinalUseCase,
        cerrar: CerrarFinalUseCase,
        reabrir: ReabrirFinalUseCase,
    ) -> None:
        """Recibe los casos de uso."""
        self._consultar = consultar
        self._tablero = tablero
        self._cerrar = cerrar
        self._reabrir = reabrir

    async def consultar(self, pedido: PedidoSobreGrupo) -> FinalSalida:
        """La de un grupo, con lo que puede ver quien consulta."""
        return presentar_final(await self._consultar.execute(pedido))

    async def tablero(self, pedido: PedidoEnComision) -> list[GrupoDelTableroFinalSalida]:
        """Cómo va cada grupo de la comisión."""
        return presentar_tablero_final(await self._tablero.execute(pedido))

    async def cerrar(self, pedido: PedidoDeCierreFinal) -> FinalSalida:
        """Cierra la nota final del grupo."""
        await self._cerrar.execute(pedido)
        return await self.consultar(pedido)

    async def reabrir(self, pedido: PedidoSobreGrupo) -> FinalSalida:
        """Reabre la nota final del grupo."""
        await self._reabrir.execute(pedido)
        return await self.consultar(pedido)


class CargaFinalController:
    """Carga el material, los orales y las ausencias; devuelve la evaluación final como quedó."""

    def __init__(
        self,
        consultar: ConsultarFinalUseCase,
        material: EvaluarMaterialUseCase,
        oral: PonerOralUseCase,
        ausencia: MarcarAusenciaUseCase,
    ) -> None:
        """Recibe los casos de uso."""
        self._consultar = consultar
        self._material = material
        self._oral = oral
        self._ausencia = ausencia

    async def evaluar_material(self, pedido: PedidoDeMaterial) -> FinalSalida:
        """Califica el material del grupo."""
        await self._material.execute(pedido)
        return presentar_final(await self._consultar.execute(pedido))

    async def poner_oral(self, pedido: PedidoDeOral) -> FinalSalida:
        """Pone la nota del oral de un estudiante."""
        await self._oral.execute(pedido)
        return presentar_final(await self._consultar.execute(pedido))

    async def marcar_ausencia(self, pedido: PedidoDeAusencia) -> FinalSalida:
        """Marca o quita la ausencia de un estudiante."""
        await self._ausencia.execute(pedido)
        return presentar_final(await self._consultar.execute(pedido))
