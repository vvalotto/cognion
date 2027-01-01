"""Casos de uso para revisar la nota final de un grupo, cerrarla y reabrirla (`RF-33`)."""

from __future__ import annotations

from src.trabajos_practicos.entities.docente_de_final import DocenteDeFinal
from src.trabajos_practicos.entities.final_del_grupo import FinalDelGrupo
from src.trabajos_practicos.entities.ports.final_repository_port import FinalRepositoryPort
from src.trabajos_practicos.entities.ports.participantes_port import ParticipantesPort
from src.trabajos_practicos.entities.revision_final import RevisionFinal
from src.trabajos_practicos.use_cases.finales_service import FinalesService
from src.trabajos_practicos.use_cases.pedidos import (
    PedidoDeCierreFinal,
    PedidoEnComision,
    PedidoSobreGrupo,
)


class ConsultarFinalUseCase:
    """La evaluación final de un grupo, con su historial."""

    def __init__(
        self,
        finales: FinalesService,
        repositorio: FinalRepositoryPort,
        participantes: ParticipantesPort,
    ) -> None:
        """Recibe el servicio y el repositorio, y la consulta de participantes."""
        self._finales = finales
        self._repositorio = repositorio
        self._participantes = participantes

    async def execute(self, pedido: PedidoSobreGrupo) -> RevisionFinal:
        """Para cualquier docente de la comisión; qué ve lo decide el presenter."""
        final = await self._finales.para_consultar(pedido)
        revision = RevisionFinal(final, await self._repositorio.historial(pedido.grupo_id), {})
        revision.nombres.update(await self._participantes.nombres(revision.cuentas()))
        return revision


class ConsultarTableroFinalUseCase:
    """Cómo va la nota final de cada grupo de la comisión."""

    def __init__(self, finales: FinalesService) -> None:
        """Recibe el servicio de evaluaciones finales."""
        self._finales = finales

    async def execute(self, pedido: PedidoEnComision) -> list[FinalDelGrupo]:
        """Las de todos los grupos, por número."""
        return (await self._finales.resumen(pedido)).finales


class CerrarFinalUseCase:
    """Da por buenas las notas finales de un grupo: recién ahí las ve cada estudiante."""

    def __init__(self, finales: FinalesService) -> None:
        """Recibe el servicio de evaluaciones finales."""
        self._finales = finales

    async def execute(self, pedido: PedidoDeCierreFinal) -> None:
        """Cierra; levanta `NotasPendientes` o, si no son las que se vieron, `NotaCambiada`."""
        final = await self._finales.en_exclusiva(pedido)
        DocenteDeFinal(final).cerrar(pedido.notas)
        await self._finales.guardar(final)


class ReabrirFinalUseCase:
    """Permite volver a corregir; los estudiantes dejan de ver su nota."""

    def __init__(self, finales: FinalesService) -> None:
        """Recibe el servicio de evaluaciones finales."""
        self._finales = finales

    async def execute(self, pedido: PedidoSobreGrupo) -> None:
        """Reabre; levanta `NotaFinalNoCerrada` si no estaba cerrada."""
        final = await self._finales.en_exclusiva(pedido)
        final.evaluacion.reabrir(final.grupos.firma)
        await self._finales.guardar(final)
