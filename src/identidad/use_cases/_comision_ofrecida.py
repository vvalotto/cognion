"""Qué comisión se le puede ofrecer a un estudiante por autoservicio (`US-13.2.2`, `US-13.2.3`)."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.comision import Comision
from src.identidad.entities.errors import ComisionNoExiste, MateriaDeshabilitada
from src.identidad.entities.ports.comision_repository_port import ComisionRepositoryPort
from src.identidad.entities.ports.materia_port import MateriaPort


async def comision_ofrecida(
    comisiones: ComisionRepositoryPort, materias: MateriaPort, comision_id: UUID
) -> Comision:
    """La comisión, si se ofrece: abierta, habilitada, de una materia activa y con docente.

    Levanta `ComisionNoExiste`, `ComisionCerrada`, `ComisionDeshabilitada`, `MateriaDeshabilitada`
    o `ComisionSinDocente` según lo que falle.
    """
    comision = await comisiones.obtener_por_id(comision_id)
    if comision is None:
        raise ComisionNoExiste(comision_id)
    comision.exigir_admite_estudiantes()
    materia = await materias.obtener(comision.materia_id)
    if materia is None or not materia.activa:
        raise MateriaDeshabilitada(comision.materia_id)
    comision.exigir_tiene_docente()
    return comision
