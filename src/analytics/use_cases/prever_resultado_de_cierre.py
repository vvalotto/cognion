"""Caso de uso: vista previa del resultado final de una comisión abierta (`US-MF-04c`).

Calcula lo que daría el cierre en este momento con los parámetros pedidos. No guarda nada.
"""

from __future__ import annotations

from uuid import UUID

from src.analytics.entities.calculo.parametros import ParametrosDeCalculo
from src.analytics.entities.calculo.politica import POLITICA_VIGENTE, politica_por_id
from src.analytics.entities.calculo.resultado import calcular_filas
from src.analytics.entities.resultado_de_cierre import FilaDeResultado
from src.analytics.use_cases._acceso_a_comision import AccesoAComision, exigir_abierta
from src.analytics.use_cases._datos_de_cierre import LectorDeDatosDeCierre


class PreverResultadoDeCierreUseCase:
    """Calcula las filas del resultado sin tomar la foto."""

    def __init__(self, acceso: AccesoAComision, lector: LectorDeDatosDeCierre) -> None:
        """Recibe la verificación de acceso y el lector de datos."""
        self._acceso = acceso
        self._lector = lector

    async def execute(
        self, comision_id: UUID, docente_id: UUID, parametros: ParametrosDeCalculo
    ) -> tuple[FilaDeResultado, ...]:
        """Filas de `comision_id` con `parametros`.

        403 sin asignación, 404 si no existe, 409 si está cerrada, 422 sin estudiantes.
        """
        comision = exigir_abierta(await self._acceso.comision(docente_id, comision_id))
        lectura = await self._lector.leer(comision)
        return calcular_filas(lectura.datos, politica_por_id(POLITICA_VIGENTE), parametros)
