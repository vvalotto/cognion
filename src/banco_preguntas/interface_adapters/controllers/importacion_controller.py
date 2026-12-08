"""Controller del comando: importar preguntas desde un archivo (`US-MF-01`)."""

from __future__ import annotations

from uuid import UUID

from src.banco_preguntas.interface_adapters.controllers.lectura_importada import (
    ArchivoLeido,
    lecturas_de,
)
from src.banco_preguntas.interface_adapters.presenters.importacion_presenter import (
    ImportacionSalida,
    presentar_importacion,
)
from src.banco_preguntas.use_cases.importar_preguntas import ImportarPreguntasUseCase


class ImportacionController:
    """Adapta la request de importación a su caso de uso."""

    def __init__(self, importar: ImportarPreguntasUseCase) -> None:
        """Recibe el caso de uso de importación."""
        self._importar = importar

    async def importar(
        self, banco_id: UUID, archivo: ArchivoLeido, docente_id: UUID | None = None
    ) -> ImportacionSalida:
        """Importa las preguntas nuevas del archivo y presenta el resultado."""
        resultado = await self._importar.execute(
            banco_id, lecturas_de(archivo), archivo.mensaje, docente_id
        )
        return presentar_importacion(resultado)
