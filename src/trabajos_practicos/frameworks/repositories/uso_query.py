"""Lecturas para la interfaz pública: qué comisiones, materias y cuentas usan."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import literal, select, union_all
from sqlalchemy.ext.asyncio import AsyncSession

from src.trabajos_practicos.frameworks.db.models import (
    AnulacionModel,
    AplicacionModel,
    DocenteDeEntregaModel,
    DocenteDelGrupoModel,
    EvaluacionDocenteModel,
    FinalEstudianteModel,
    HistorialDeEvaluacionModel,
    HistorialFinalModel,
    HistorialModel,
    IntegranteAlCierreModel,
    IntegranteModel,
    TrabajoPracticoModel,
)


async def comision_tiene_trabajo(session: AsyncSession, comision_id: UUID) -> bool:
    """Si la comisión tiene un trabajo práctico aplicado."""
    consulta = select(AplicacionModel.trabajo_id).where(AplicacionModel.comision_id == comision_id)
    return (await session.execute(consulta.limit(1))).first() is not None


async def materia_tiene_trabajos(session: AsyncSession, materia_id: UUID) -> bool:
    """Si la materia tiene algún trabajo práctico."""
    consulta = select(TrabajoPracticoModel.id).where(TrabajoPracticoModel.materia_id == materia_id)
    return (await session.execute(consulta.limit(1))).first() is not None


async def cuenta_figura(session: AsyncSession, usuario_id: UUID) -> bool:
    """Si la cuenta integra o evalúa un grupo, definió o anuló algo, o está en el historial."""
    consultas = [
        select(literal(1)).where(columna == usuario_id)
        for columna in (
            IntegranteModel.estudiante_id,
            DocenteDelGrupoModel.docente_id,
            DocenteDeEntregaModel.docente_id,
            EvaluacionDocenteModel.docente_id,
            HistorialDeEvaluacionModel.docente_id,
            IntegranteAlCierreModel.estudiante_id,
            TrabajoPracticoModel.creado_por,
            AnulacionModel.docente_id,
            HistorialModel.docente_id,
            FinalEstudianteModel.estudiante_id,
            HistorialFinalModel.estudiante_id,
            HistorialFinalModel.docente_id,
        )
    ] + [
        select(literal(1)).where(columna.contains([str(usuario_id)]))
        for columna in (HistorialModel.anterior, HistorialModel.nuevo)
    ]
    return (await session.execute(union_all(*consultas).limit(1))).first() is not None
