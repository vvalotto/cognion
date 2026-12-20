"""Control previo a abrir una comisión, que comparten reabrir y reactivar (`US-13.3.3`)."""

from __future__ import annotations

from src.identidad.entities.comision import Comision
from src.identidad.entities.errors import ComisionConEstudiantesEnOtra
from src.identidad.entities.ports.conflicto_de_apertura_port import ConflictoDeAperturaPort


async def exigir_sin_estudiantes_en_otra(
    conflictos: ConflictoDeAperturaPort, comision: Comision
) -> None:
    """Levanta `ComisionConEstudiantesEnOtra` si algún inscripto cursa la materia en otra."""
    await conflictos.bloquear_inscriptos(comision.id)
    estudiantes = await conflictos.en_otra_abierta(comision.id, comision.materia_id)
    if estudiantes:
        raise ComisionConEstudiantesEnOtra(comision.id, estudiantes)
