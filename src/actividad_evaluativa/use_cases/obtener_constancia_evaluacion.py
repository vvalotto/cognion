"""Caso de uso: el Estudiante descarga la constancia en PDF de su evaluación (`US-MF-03`, RF-13)."""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.entities.constancia import ConstanciaGenerada, armar_constancia
from src.actividad_evaluativa.entities.nombre_de_archivo import nombre_de_archivo
from src.actividad_evaluativa.entities.ports.constancia_pdf_port import ConstanciaPdfPort
from src.actividad_evaluativa.use_cases.obtener_encabezado_de_constancia import (
    ObtenerEncabezadoDeConstanciaUseCase,
)
from src.actividad_evaluativa.use_cases.obtener_revision_evaluacion import (
    ObtenerRevisionEvaluacionUseCase,
)
from src.shared.entities.ports.reloj import Reloj


class ObtenerConstanciaEvaluacionUseCase:
    """Arma la constancia con la revisión existente más el encabezado y la manda a dibujar.

    Query pura: no escribe ni emite eventos. Toda regla de la revisión (que sea del estudiante,
    que esté finalizada, la respuesta correcta solo si falló) la aplica
    `ObtenerRevisionEvaluacionUseCase`; este caso de uso no la repite.
    """

    def __init__(
        self,
        revision: ObtenerRevisionEvaluacionUseCase,
        encabezado: ObtenerEncabezadoDeConstanciaUseCase,
        generador: ConstanciaPdfPort,
        reloj: Reloj,
    ) -> None:
        """Recibe la revisión, el armado del encabezado, el generador de PDF y el reloj."""
        self._revision = revision
        self._encabezado = encabezado
        self._generador = generador
        self._reloj = reloj

    async def execute(self, evaluacion_id: UUID, estudiante_id: UUID) -> ConstanciaGenerada:
        """Devuelve el PDF y el nombre del archivo, o levanta el error de dominio que corresponda.

        Levanta `EvaluacionNoExiste` si no existe o no es del estudiante, `EvaluacionNoFinalizada`
        si todavía no terminó y `ActividadNoExiste` si la actividad ya no existe.
        """
        revision = await self._revision.execute(evaluacion_id, estudiante_id)
        encabezado = await self._encabezado.execute(revision)
        constancia = armar_constancia(revision, encabezado, self._reloj.ahora())
        return ConstanciaGenerada(
            contenido=await self._generador.generar(constancia),
            nombre_archivo=nombre_de_archivo(encabezado.actividad),
        )
