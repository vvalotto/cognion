"""Modelos ORM (SQLAlchemy) del BC Trabajos prácticos.

`materia_id`, `comision_id` y los docentes son de otros contextos: se guardan sin clave foránea
(`ADR-044`).
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared.frameworks.db import Base

COMISION_UNICA = "uq_trabajo_practico_aplicacion_comision"
"""Restricción de INV-TP-16: una comisión tiene a lo sumo un trabajo práctico."""


class TrabajoPracticoModel(Base):
    """Fila de `trabajo_practico`, la raíz del agregado."""

    __tablename__ = "trabajo_practico"

    id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    materia_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False, index=True)
    nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    peso_entregas: Mapped[int] = mapped_column(Integer, nullable=False)
    peso_oral: Mapped[int] = mapped_column(Integer, nullable=False)
    peso_material: Mapped[int] = mapped_column(Integer, nullable=False)
    creado_por: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    entregas: Mapped[list[EntregaModel]] = relationship(
        cascade="all, delete-orphan", lazy="selectin", order_by="EntregaModel.orden"
    )
    aplicaciones: Mapped[list[AplicacionModel]] = relationship(
        cascade="all, delete-orphan", lazy="selectin"
    )


class EntregaModel(Base):
    """Fila de `trabajo_practico_entrega`."""

    __tablename__ = "trabajo_practico_entrega"
    __table_args__ = (UniqueConstraint("trabajo_id", "orden"),)

    id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    trabajo_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("trabajo_practico.id"), nullable=False
    )
    orden: Mapped[int] = mapped_column(Integer, nullable=False)
    nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    consigna: Mapped[str] = mapped_column(String(2000), nullable=False)
    rubrica_fija: Mapped[bool] = mapped_column(Boolean, nullable=False)
    criterios: Mapped[list[CriterioModel]] = relationship(
        cascade="all, delete-orphan", lazy="selectin", order_by="CriterioModel.orden"
    )


class CriterioModel(Base):
    """Fila de `trabajo_practico_criterio`."""

    __tablename__ = "trabajo_practico_criterio"

    id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    entrega_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("trabajo_practico_entrega.id"),
        nullable=False,
        index=True,
    )
    orden: Mapped[int] = mapped_column(Integer, nullable=False)
    texto: Mapped[str] = mapped_column(String(500), nullable=False)


class AplicacionModel(Base):
    """Fila de `trabajo_practico_aplicacion`, con `comision_id` único (INV-TP-16)."""

    __tablename__ = "trabajo_practico_aplicacion"
    __table_args__ = (UniqueConstraint("comision_id", name=COMISION_UNICA),)

    trabajo_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("trabajo_practico.id"), primary_key=True
    )
    comision_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    anulaciones: Mapped[list[AnulacionModel]] = relationship(
        cascade="all, delete-orphan", lazy="selectin", order_by="AnulacionModel.anulada_en"
    )


class AnulacionModel(Base):
    """Fila de `trabajo_practico_anulacion`: una entrega que no cuenta en una comisión."""

    __tablename__ = "trabajo_practico_anulacion"
    __table_args__ = (
        ForeignKeyConstraint(
            ["trabajo_id", "comision_id"],
            ["trabajo_practico_aplicacion.trabajo_id", "trabajo_practico_aplicacion.comision_id"],
        ),
    )

    trabajo_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    comision_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    entrega_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("trabajo_practico_entrega.id"), primary_key=True
    )
    docente_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    anulada_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
