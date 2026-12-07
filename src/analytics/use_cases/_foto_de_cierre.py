"""Toma de la foto del resultado final: lee, calcula con la política vigente y la arma."""

from __future__ import annotations

from datetime import datetime
from uuid import uuid4

from src.analytics.entities.calculo.politica import POLITICA_VIGENTE, politica_por_id
from src.analytics.entities.calculo.resultado import calcular_filas
from src.analytics.entities.ports.comision_consulta_port import CierreDeComision
from src.analytics.entities.ports.parametros_de_calculo_repository_port import (
    ParametrosDeCalculoRepositoryPort,
)
from src.analytics.entities.resultado_de_cierre import ResultadoDeCierre
from src.analytics.use_cases._datos_de_cierre import LectorDeDatosDeCierre
from src.analytics.use_cases.consultar_parametros_de_calculo import parametros_vigentes
from src.shared.entities.ports.reloj import Reloj


class TomadorDeFoto:
    """Calcula la foto de un cierre, sin guardarla."""

    def __init__(
        self,
        lector: LectorDeDatosDeCierre,
        parametros: ParametrosDeCalculoRepositoryPort,
        reloj: Reloj,
    ) -> None:
        """Recibe el lector de datos, los parámetros de las comisiones y el reloj."""
        self._lector = lector
        self._parametros = parametros
        self._reloj = reloj

    async def tomar(self, cierre: CierreDeComision, cerrada_en: datetime) -> ResultadoDeCierre:
        """Foto del cierre de `cerrada_en`, con los parámetros de la comisión."""
        lectura = await self._lector.leer(cierre)
        parametros = await parametros_vigentes(self._parametros, cierre.comision_id)
        politica = politica_por_id(POLITICA_VIGENTE)
        return ResultadoDeCierre(
            id=uuid4(),
            comision_id=cierre.comision_id,
            cerrada_en=cerrada_en,
            politica_id=politica.identificador,
            parametros=parametros,
            calculado_en=self._reloj.ahora(),
            encabezado=cierre.encabezado(lectura.materia_nombre),
            actividades=lectura.actividades,
            sesiones=lectura.sesiones,
            filas=calcular_filas(lectura.datos, politica, parametros),
        )
