"""Comisión (aula/curso) y sus docentes asignados."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from uuid import UUID, uuid4

from src.identidad.entities.errors import (
    ComisionCerrada,
    ComisionDeshabilitada,
    ComisionNoCerrada,
    ComisionSinDocente,
    ComisionYaCerrada,
)


@dataclass
class Comision:
    """Comisión de una materia, con el administrador que la creó y sus docentes."""

    id: UUID
    materia_id: UUID
    horario: str
    administrador_id: UUID
    docentes_asignados: list[UUID] = field(default_factory=list)
    activa: bool = True
    cerrada: bool = False
    cerrada_por: UUID | None = None
    cerrada_en: datetime | None = None
    reabierta_por: UUID | None = None
    reabierta_en: datetime | None = None

    @staticmethod
    def crear(materia_id: UUID, horario: str, administrador_id: UUID) -> Comision:
        """Crea una `Comision` nueva sin docentes asignados."""
        return Comision(
            id=uuid4(),
            materia_id=materia_id,
            horario=horario,
            administrador_id=administrador_id,
        )

    def asignar_docente(self, docente_id: UUID) -> None:
        """Agrega un docente a la comisión si todavía no está asignado."""
        if docente_id not in self.docentes_asignados:
            self.docentes_asignados.append(docente_id)

    def cambiar_horario(self, horario: str) -> None:
        """Corrige el horario de la comisión (típicamente, un error de tipeo al crearla)."""
        self.horario = horario

    def deshabilitar(self) -> None:
        """Da de baja lógica la comisión (tiene estudiantes inscriptos, no se puede borrar)."""
        self.activa = False

    def activar(self) -> None:
        """Reactiva una comisión previamente deshabilitada."""
        self.activa = True

    def cerrar(self, docente_id: UUID, ahora: datetime) -> None:
        """Cierra la comisión: sus estudiantes terminaron de cursar (`US-MF-04a`).

        Levanta `ComisionDeshabilitada` si está dada de baja y `ComisionYaCerrada` si ya estaba
        cerrada. Registra quién y cuándo; la reapertura anterior queda como último dato conocido.
        """
        self.exigir_cerrable()
        self.cerrada = True
        self.cerrada_por = docente_id
        self.cerrada_en = ahora

    def exigir_cerrable(self) -> None:
        """Levanta `ComisionDeshabilitada` o `ComisionYaCerrada` si no se puede cerrar."""
        if not self.activa:
            raise ComisionDeshabilitada(self.id)
        if self.cerrada:
            raise ComisionYaCerrada(self.id)

    def reabrir(self, docente_id: UUID, ahora: datetime) -> None:
        """Vuelve a abrir una comisión cerrada y registra quién y cuándo.

        Levanta `ComisionDeshabilitada` si está dada de baja (hay que activarla primero) y
        `ComisionNoCerrada` si no estaba cerrada.
        """
        if not self.activa:
            raise ComisionDeshabilitada(self.id)
        if not self.cerrada:
            raise ComisionNoCerrada(self.id)
        self.cerrada = False
        self.reabierta_por = docente_id
        self.reabierta_en = ahora

    def exigir_tiene_docente(self) -> None:
        """Levanta `ComisionSinDocente` si nadie la tiene asignada (`US-13.2.2`)."""
        if not self.docentes_asignados:
            raise ComisionSinDocente(self.id)

    def exigir_abierta(self) -> None:
        """Levanta `ComisionCerrada` si la comisión está cerrada (`US-MF-04a`)."""
        if self.cerrada:
            raise ComisionCerrada(self.id)

    def exigir_admite_estudiantes(self) -> None:
        """Una sola regla de alta: la comisión debe estar activa y abierta (`US-RT-05`).

        Levanta `ComisionDeshabilitada` si está dada de baja y `ComisionCerrada` si está cerrada.
        La usan el autoregistro, el registro por invitación y la generación de invitaciones.
        """
        if not self.activa:
            raise ComisionDeshabilitada(self.id)
        self.exigir_abierta()
