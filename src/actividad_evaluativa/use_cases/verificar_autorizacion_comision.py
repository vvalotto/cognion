"""Servicio compartido de autorización por Comisión/Materia (`US-ADJ-57`)."""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.actividad_evaluativa.use_cases._autorizacion_docente import (
    exigir_docente_de_comision,
    exigir_docente_de_materia,
)
from src.actividad_evaluativa.use_cases._comision_abierta import exigir_comision_abierta


class VerificarAutorizacionComisionService:
    """Encapsula `ComisionConsultaPort` tras un único dependiente.

    La autorización del Docente por comisión es una responsabilidad propia, compartida por varios
    casos de uso de este BC (`US-ADJ-57`), igual que `VerificarAutorizacionMateriaService` en
    Banco de Preguntas: se resuelve en un solo lugar.
    """

    def __init__(self, comision_consulta: ComisionConsultaPort) -> None:
        """Recibe el puerto de consulta de Comisión."""
        self._comision_consulta = comision_consulta

    async def verificar_materia(self, docente_id: UUID, materia_id: UUID) -> None:
        """Levanta `MateriaNoAutorizada` si el Docente no tiene ninguna Comisión en `materia_id`."""
        await exigir_docente_de_materia(self._comision_consulta, docente_id, materia_id)

    async def verificar_comision(self, docente_id: UUID, comision_id: UUID) -> None:
        """Levanta `ComisionNoAutorizada` si el Docente no está asignado a `comision_id`."""
        await exigir_docente_de_comision(self._comision_consulta, docente_id, comision_id)

    async def verificar_abierta(self, comision_id: UUID) -> None:
        """Levanta `ComisionCerrada` si `comision_id` está cerrada (`US-MF-04a`)."""
        await exigir_comision_abierta(self._comision_consulta, comision_id)
