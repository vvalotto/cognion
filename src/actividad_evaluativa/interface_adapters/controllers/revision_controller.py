"""Controller de la API para la revisión de una evaluación finalizada.

US-3.2.3, RF-13, US-ADJ-44.
"""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.interface_adapters.presenters.evaluacion_presenter import (
    RevisionEvaluacionSalida,
    presentar_revision,
)
from src.actividad_evaluativa.use_cases.obtener_revision_como_docente import (
    ObtenerRevisionComoDocenteUseCase,
)
from src.actividad_evaluativa.use_cases.obtener_revision_evaluacion import (
    ObtenerRevisionEvaluacionUseCase,
)


class RevisionController:
    """Adapta requests HTTP a la query de revisión — separado de `EvaluacionesController`.

    Command/query aparte, mismo criterio ya aplicado en Incremento 2
    (`BancosController`/`PreguntasController`, `CuentasController`/`UsuariosController`) para
    no repetir el CRITICAL de CBO que salió tres veces al mezclar ambos en un solo controller.
    """

    def __init__(
        self,
        obtener_revision_evaluacion: ObtenerRevisionEvaluacionUseCase,
        obtener_revision_como_docente: ObtenerRevisionComoDocenteUseCase,
    ) -> None:
        """Recibe la query de revisión propia y la que pide un Docente."""
        self._obtener_revision_evaluacion = obtener_revision_evaluacion
        self._obtener_revision_como_docente = obtener_revision_como_docente

    async def obtener_revision(
        self, evaluacion_id: UUID, estudiante_id: UUID
    ) -> RevisionEvaluacionSalida:
        """Devuelve la revisión de la propia evaluación del Estudiante."""
        return presentar_revision(
            await self._obtener_revision_evaluacion.execute(evaluacion_id, estudiante_id)
        )

    async def obtener_revision_como_docente(
        self, evaluacion_id: UUID, docente_id: UUID
    ) -> RevisionEvaluacionSalida:
        """Devuelve la revisión si el estudiante es de una comisión del Docente (`US-ADJ-44`)."""
        return presentar_revision(
            await self._obtener_revision_como_docente.execute(evaluacion_id, docente_id)
        )
