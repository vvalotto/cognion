"""La regla de acceso del docente, en un solo lugar (`US-RT-08`, `ACT-PR-05`).

Un docente solo opera sobre las materias y comisiones a las que está asignado. No hay un modo
«sin filtro»: el identificador del docente es obligatorio y un administrador no pasa por estos
casos de uso (sus endpoints exigen el rol de docente). Lo usan el servicio de autorización por
comisión y los casos de uso que tienen el puerto a mano, para que no haya otra copia.
"""

from __future__ import annotations

from uuid import UUID

from src.actividad_evaluativa.entities.errors import ComisionNoAutorizada, MateriaNoAutorizada
from src.actividad_evaluativa.entities.ports.comision_consulta_port import ComisionConsultaPort


async def exigir_docente_de_materia(
    comision_consulta: ComisionConsultaPort, docente_id: UUID, materia_id: UUID
) -> None:
    """Levanta `MateriaNoAutorizada` si el docente no tiene ninguna comisión en la materia."""
    if not await comision_consulta.esta_asignado_a_materia(docente_id, materia_id):
        raise MateriaNoAutorizada(materia_id)


async def exigir_docente_de_comision(
    comision_consulta: ComisionConsultaPort, docente_id: UUID, comision_id: UUID
) -> None:
    """Levanta `ComisionNoAutorizada` si el docente no está asignado a la comisión."""
    if not await comision_consulta.esta_asignado_a_comision(docente_id, comision_id):
        raise ComisionNoAutorizada(comision_id)
