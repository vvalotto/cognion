"""Inscripción de un estudiante en una comisión (`US-13.1.1`, `ADR-042`)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID

from src.identidad.entities.errors import InscripcionNoActiva


class EstadoInscripcion(StrEnum):
    """Si el estudiante sigue en la comisión o se fue de ella."""

    ACTIVA = "activa"
    DE_BAJA = "de_baja"


@dataclass
class Inscripcion:
    """Vínculo entre un estudiante y una comisión; hay a lo sumo una por par.

    No se borra al dejar la materia: queda `de_baja`, con la fecha y quién lo hizo, y se reactiva
    si el estudiante vuelve. Que esté *cursando* depende además de que la comisión siga abierta.
    """

    estudiante_id: UUID
    comision_id: UUID
    inscripta_en: datetime
    estado: EstadoInscripcion = EstadoInscripcion.ACTIVA
    baja_en: datetime | None = None
    baja_por: UUID | None = None

    @property
    def esta_activa(self) -> bool:
        """Si la inscripción no fue dada de baja."""
        return self.estado is EstadoInscripcion.ACTIVA

    def dar_de_baja(self, por: UUID, ahora: datetime) -> None:
        """Marca la baja. Levanta `InscripcionNoActiva` si ya estaba dada de baja."""
        if not self.esta_activa:
            raise InscripcionNoActiva(self.comision_id)
        self.estado = EstadoInscripcion.DE_BAJA
        self.baja_en = ahora
        self.baja_por = por

    def reactivar(self, ahora: datetime) -> None:
        """Vuelve a dejarla activa desde `ahora`, sin los datos de la baja anterior."""
        self.estado = EstadoInscripcion.ACTIVA
        self.inscripta_en = ahora
        self.baja_en = None
        self.baja_por = None
