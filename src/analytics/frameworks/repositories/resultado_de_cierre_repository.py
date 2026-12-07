"""Repositorio SQL de las fotos del resultado final (`US-MF-04b`, `ADR-038`).

Hace `flush()`, no `commit()`: confirma la unidad de trabajo del request (`ADR-028`).
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any, cast
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from src.analytics.entities.calculo.parametros import (
    DatosDeParametros,
    ParametrosDeCalculo,
)
from src.analytics.entities.ports.resultado_de_cierre_repository_port import (
    ResultadoDeCierreRepositoryPort,
)
from src.analytics.entities.resultado_de_cierre import (
    ActividadConsiderada,
    EncabezadoDeCierre,
    FilaDeResultado,
    ResultadoDeCierre,
    SesionConsiderada,
)
from src.analytics.frameworks.db.models import ResultadoDeCierreModel


class SQLAlchemyResultadoDeCierreRepository(ResultadoDeCierreRepositoryPort):
    """Guarda cada foto una sola vez por `(comision_id, cerrada_en)`."""

    def __init__(self, session: AsyncSession) -> None:
        """Recibe la sesión async de la unidad de trabajo."""
        self._session = session

    async def obtener(self, comision_id: UUID, cerrada_en: datetime) -> ResultadoDeCierre | None:
        """Ver `ResultadoDeCierreRepositoryPort.obtener`."""
        resultado = await self._session.execute(
            select(ResultadoDeCierreModel).where(
                ResultadoDeCierreModel.comision_id == comision_id,
                ResultadoDeCierreModel.cerrada_en == cerrada_en,
            )
        )
        modelo = resultado.scalar_one_or_none()
        return None if modelo is None else _a_entidad(modelo)

    async def guardar(self, resultado: ResultadoDeCierre) -> ResultadoDeCierre:
        """Inserta si falta y devuelve la que quedó: con dos pedidos a la vez, gana una sola."""
        await self._session.execute(
            insert(ResultadoDeCierreModel)
            .values(**_a_columnas(resultado))
            .on_conflict_do_nothing(constraint="uq_resultado_de_cierre")
        )
        await self._session.flush()
        guardado = await self.obtener(resultado.comision_id, resultado.cerrada_en)
        assert guardado is not None  # recién insertado o ya existente
        return guardado


def _a_columnas(resultado: ResultadoDeCierre) -> dict[str, Any]:
    """Los valores de la fila de una foto."""
    return {
        "id": resultado.id,
        "comision_id": resultado.comision_id,
        "cerrada_en": resultado.cerrada_en,
        "politica_id": resultado.politica_id,
        "parametros": resultado.parametros.como_datos(),
        "calculado_en": resultado.calculado_en,
        "resultado": _a_datos(resultado),
    }


def _a_datos(resultado: ResultadoDeCierre) -> dict[str, Any]:
    """Forma JSON de lo que la foto guarda además de sus columnas."""
    return {
        "encabezado": {
            "materia_nombre": resultado.encabezado.materia_nombre,
            "horario": resultado.encabezado.horario,
            "cerrada_por_nombre": resultado.encabezado.cerrada_por_nombre,
        },
        "actividades": [{"id": str(a.id), "titulo": a.titulo} for a in resultado.actividades],
        "sesiones": [
            {"id": str(s.id), "finalizada_en": s.finalizada_en.isoformat()}
            for s in resultado.sesiones
        ],
        "filas": [
            {
                "estudiante_id": str(f.estudiante_id),
                "nombre": f.nombre,
                "evaluaciones": _texto(f.evaluaciones),
                "en_vivo": _texto(f.en_vivo),
                "final": _texto(f.final),
            }
            for f in resultado.filas
        ],
    }


def _a_entidad(modelo: ResultadoDeCierreModel) -> ResultadoDeCierre:
    """Reconstruye la foto desde su fila."""
    datos = modelo.resultado
    encabezado = datos["encabezado"]
    return ResultadoDeCierre(
        id=modelo.id,
        comision_id=modelo.comision_id,
        cerrada_en=modelo.cerrada_en,
        politica_id=modelo.politica_id,
        parametros=ParametrosDeCalculo.desde_datos(cast(DatosDeParametros, modelo.parametros)),
        calculado_en=modelo.calculado_en,
        encabezado=EncabezadoDeCierre(
            materia_nombre=encabezado["materia_nombre"],
            horario=encabezado["horario"],
            cerrada_por_nombre=encabezado["cerrada_por_nombre"],
        ),
        actividades=tuple(
            ActividadConsiderada(id=UUID(a["id"]), titulo=a["titulo"]) for a in datos["actividades"]
        ),
        sesiones=tuple(
            SesionConsiderada(
                id=UUID(s["id"]), finalizada_en=datetime.fromisoformat(s["finalizada_en"])
            )
            for s in datos["sesiones"]
        ),
        filas=tuple(
            FilaDeResultado(
                estudiante_id=UUID(f["estudiante_id"]),
                nombre=f["nombre"],
                evaluaciones=_decimal(f["evaluaciones"]),
                en_vivo=_decimal(f["en_vivo"]),
                final=_decimal(f["final"]),
            )
            for f in datos["filas"]
        ),
    )


def _texto(valor: Decimal | None) -> str | None:
    """Un `Decimal` viaja como texto para no perder exactitud en el JSON."""
    return None if valor is None else str(valor)


def _decimal(texto: str | None) -> Decimal | None:
    """Inversa de `_texto`."""
    return None if texto is None else Decimal(texto)
