"""Modelo ORM de Analytics: la foto del resultado final de una comisión (`US-MF-04b`, `ADR-038`)."""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import Boolean, DateTime, Numeric, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from src.shared.frameworks.db import Base


class ResultadoDeCierreModel(Base):
    """Fila de `resultado_de_cierre`: una foto inmutable por cierre de comisión."""

    __tablename__ = "resultado_de_cierre"
    __table_args__ = (UniqueConstraint("comision_id", "cerrada_en", name="uq_resultado_de_cierre"),)

    id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    comision_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False, index=True)
    cerrada_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    politica_id: Mapped[str] = mapped_column(String(50), nullable=False)
    parametros: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)
    calculado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    resultado: Mapped[dict[str, Any]] = mapped_column(JSONB, nullable=False)


class ParametrosDeCalculoModel(Base):
    """Fila de `parametros_de_calculo`: los vigentes de una comisión (`US-MF-04c`)."""

    __tablename__ = "parametros_de_calculo"

    comision_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    peso_evaluaciones: Mapped[Decimal] = mapped_column(Numeric(3, 2), nullable=False)
    no_realizada_cuenta_cero: Mapped[bool] = mapped_column(Boolean, nullable=False)
    actualizado_por: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    actualizado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
