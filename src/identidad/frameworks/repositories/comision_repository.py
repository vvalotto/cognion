"""Gateway SQLAlchemy que implementa `ComisionRepositoryPort`."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.identidad.entities.comision import Comision
from src.identidad.entities.ports.comision_repository_port import ComisionRepositoryPort
from src.identidad.frameworks.db.models import ComisionModel, DocenteModel


class SQLAlchemyComisionRepository(ComisionRepositoryPort):
    """Persiste y recupera comisiones usando SQLAlchemy async."""

    def __init__(self, session: AsyncSession) -> None:
        """Recibe la sesión async a usar en las operaciones."""
        self._session = session

    async def guardar(self, comision: Comision) -> None:
        """Guarda una comisión nueva."""
        self._session.add(
            ComisionModel(
                id=comision.id,
                materia_id=comision.materia_id,
                horario=comision.horario,
                administrador_id=comision.administrador_id,
            )
        )
        await self._session.flush()

    async def obtener_por_id(self, comision_id: UUID) -> Comision | None:
        """Busca una comisión por id junto con sus docentes, o `None` si no existe."""
        modelo = await self._session.get(
            ComisionModel, comision_id, options=[selectinload(ComisionModel.docentes)]
        )
        if modelo is None:
            return None
        return Comision(
            id=modelo.id,
            materia_id=modelo.materia_id,
            horario=modelo.horario,
            administrador_id=modelo.administrador_id,
            docentes_asignados=[docente.id for docente in modelo.docentes],
            activa=modelo.activa,
            cerrada=modelo.cerrada,
            cerrada_por=modelo.cerrada_por,
            cerrada_en=modelo.cerrada_en,
            reabierta_por=modelo.reabierta_por,
            reabierta_en=modelo.reabierta_en,
        )

    async def actualizar(self, comision: Comision) -> None:
        """Guarda `horario`, `activa`, el estado de cierre y los docentes nuevos asignados a una comisión existente."""
        modelo = await self._session.get(
            ComisionModel, comision.id, options=[selectinload(ComisionModel.docentes)]
        )
        if modelo is None:
            raise ValueError(f"Comisión '{comision.id}' no existe.")

        modelo.horario = comision.horario
        modelo.activa = comision.activa
        modelo.cerrada = comision.cerrada
        modelo.cerrada_por = comision.cerrada_por
        modelo.cerrada_en = comision.cerrada_en
        modelo.reabierta_por = comision.reabierta_por
        modelo.reabierta_en = comision.reabierta_en

        ids_actuales = {docente.id for docente in modelo.docentes}
        for docente_id in comision.docentes_asignados:
            if docente_id not in ids_actuales:
                docente_model = await self._session.get(DocenteModel, docente_id)
                if docente_model is not None:
                    modelo.docentes.append(docente_model)

        await self._session.flush()

    async def eliminar(self, comision_id: UUID) -> None:
        """Borra físicamente una comisión sin estudiantes inscriptos ni docentes asignados."""
        modelo = await self._session.get(ComisionModel, comision_id)
        if modelo is None:
            return
        await self._session.delete(modelo)
        await self._session.flush()
