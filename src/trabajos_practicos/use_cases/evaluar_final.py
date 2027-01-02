"""Casos de uso para cargar la entrega final: el material, los orales y las ausencias (`RF-32`)."""

from __future__ import annotations

from src.trabajos_practicos.entities.docente_de_final import DocenteDeFinal
from src.trabajos_practicos.use_cases.finales_service import FinalesService
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoDeAusencia,
    PedidoDeMaterial,
    PedidoDeOral,
)


class EvaluarMaterialUseCase:
    """Califica el material del grupo; lo cambia cualquiera de sus docentes."""

    def __init__(self, finales: FinalesService) -> None:
        """Recibe el servicio de evaluaciones finales."""
        self._finales = finales

    async def execute(self, pedido: PedidoDeMaterial) -> None:
        """Guarda el valor."""
        final = await self._finales.para_modificar(pedido)
        DocenteDeFinal(final).evaluar_material(pedido.calificacion())
        await self._finales.guardar(final)


class PonerOralUseCase:
    """Pone la nota del oral de un estudiante, la de quien la pide."""

    def __init__(self, finales: FinalesService) -> None:
        """Recibe el servicio de evaluaciones finales."""
        self._finales = finales

    async def execute(self, pedido: PedidoDeOral) -> None:
        """Guarda la nota; levanta `EstudianteNoIntegra` si no es del grupo."""
        final = await self._finales.para_modificar(pedido)
        DocenteDeFinal(final).poner_oral(pedido.estudiante_id, pedido.nota)
        await self._finales.guardar(final)


class MarcarAusenciaUseCase:
    """Marca que un estudiante no se presentó al oral, o lo deshace."""

    def __init__(self, finales: FinalesService) -> None:
        """Recibe el servicio de evaluaciones finales."""
        self._finales = finales

    async def execute(self, pedido: PedidoDeAusencia) -> None:
        """Guarda la ausencia; levanta `EstudianteNoIntegra` si no es del grupo."""
        final = await self._finales.para_modificar(pedido)
        DocenteDeFinal(final).marcar_ausencia(pedido.estudiante_id, pedido.ausente)
        await self._finales.guardar(final)
