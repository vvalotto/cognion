"""Controller de la consulta: vista previa de una importación (`US-MF-01`)."""

from __future__ import annotations

from uuid import UUID

from src.banco_preguntas.interface_adapters.controllers.lectura_importada import (
    ArchivoLeido,
    lecturas_de,
    rechazo_de,
)
from src.banco_preguntas.interface_adapters.presenters.importacion_presenter import (
    VistaPreviaSalida,
    presentar_vista_previa,
)
from src.banco_preguntas.use_cases.previsualizar_importacion import (
    PrevisualizarImportacionUseCase,
)


class VistaPreviaImportacionController:
    """Adapta la request de vista previa a su caso de uso; no escribe."""

    def __init__(self, previsualizar: PrevisualizarImportacionUseCase) -> None:
        """Recibe el caso de uso de vista previa."""
        self._previsualizar = previsualizar

    async def vista_previa(
        self, banco_id: UUID, archivo: ArchivoLeido, docente_id: UUID | None = None
    ) -> VistaPreviaSalida:
        """Analiza el archivo y lo presenta."""
        analisis = await self._previsualizar.execute(banco_id, lecturas_de(archivo), docente_id)
        return presentar_vista_previa(analisis, rechazo_de(archivo))
