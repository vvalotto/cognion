"""Modelos ORM (SQLAlchemy) del BC Trabajos prácticos.

`materia_id`, `comision_id` y los docentes son de otros contextos: se guardan sin clave foránea
(`ADR-044`).
"""

from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    String,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared.frameworks.db import Base

COMISION_UNICA = "uq_trabajo_practico_aplicacion_comision"
"""Restricción de INV-TP-16: una comisión tiene a lo sumo un trabajo práctico."""

ESTUDIANTE_UNICO = "uq_trabajo_practico_integrante_estudiante"
"""Restricción de INV-TP-05: un estudiante figura en un solo grupo de la comisión."""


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


class GrupoModel(Base):
    """Fila de `trabajo_practico_grupo`, la raíz del agregado `Grupo`."""

    __tablename__ = "trabajo_practico_grupo"
    __table_args__ = (
        ForeignKeyConstraint(
            ["trabajo_id", "comision_id"],
            ["trabajo_practico_aplicacion.trabajo_id", "trabajo_practico_aplicacion.comision_id"],
        ),
        UniqueConstraint("trabajo_id", "comision_id", "numero"),
    )

    id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    trabajo_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    comision_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    numero: Mapped[int] = mapped_column(Integer, nullable=False)
    integrantes: Mapped[list[IntegranteModel]] = relationship(
        cascade="all, delete-orphan", lazy="selectin"
    )
    docentes: Mapped[list[DocenteDelGrupoModel]] = relationship(
        cascade="all, delete-orphan", lazy="selectin"
    )
    docentes_por_entrega: Mapped[list[DocenteDeEntregaModel]] = relationship(
        cascade="all, delete-orphan", lazy="selectin"
    )


class IntegranteModel(Base):
    """Fila de `trabajo_practico_integrante`; `comision_id` se repite para la restricción."""

    __tablename__ = "trabajo_practico_integrante"
    __table_args__ = (UniqueConstraint("comision_id", "estudiante_id", name=ESTUDIANTE_UNICO),)

    grupo_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("trabajo_practico_grupo.id"), primary_key=True
    )
    estudiante_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    comision_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)


class DocenteDelGrupoModel(Base):
    """Fila de `trabajo_practico_grupo_docente`: quién evalúa al grupo."""

    __tablename__ = "trabajo_practico_grupo_docente"

    grupo_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("trabajo_practico_grupo.id"), primary_key=True
    )
    docente_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)


class DocenteDeEntregaModel(Base):
    """Fila de `trabajo_practico_entrega_docente`: quién lo evalúa solo en una entrega."""

    __tablename__ = "trabajo_practico_entrega_docente"

    grupo_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("trabajo_practico_grupo.id"), primary_key=True
    )
    entrega_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("trabajo_practico_entrega.id"), primary_key=True
    )
    docente_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)


class HistorialModel(Base):
    """Fila de `trabajo_practico_historial`: qué cambió, quién y cuándo. Solo se agregan."""

    __tablename__ = "trabajo_practico_historial"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    grupo_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("trabajo_practico_grupo.id"), nullable=False, index=True
    )
    entrega_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("trabajo_practico_entrega.id"), nullable=True
    )
    hecho: Mapped[str] = mapped_column(String(50), nullable=False)
    anterior: Mapped[list[str]] = mapped_column(JSONB, nullable=False)
    nuevo: Mapped[list[str]] = mapped_column(JSONB, nullable=False)
    docente_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class EvaluacionModel(Base):
    """Fila de `trabajo_practico_evaluacion`: la que se bloquea para evaluar a un grupo."""

    __tablename__ = "trabajo_practico_evaluacion"

    grupo_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("trabajo_practico_grupo.id"), primary_key=True
    )
    entrega_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("trabajo_practico_entrega.id"), primary_key=True
    )
    estado: Mapped[str] = mapped_column(String(20), nullable=False)
    primer_cierre_en: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    docentes: Mapped[list[EvaluacionDocenteModel]] = relationship(
        cascade="all, delete-orphan", lazy="selectin"
    )
    integrantes: Mapped[list[IntegranteAlCierreModel]] = relationship(
        cascade="all, delete-orphan", lazy="selectin"
    )


class IntegranteAlCierreModel(Base):
    """Fila de `trabajo_practico_evaluacion_integrante`: para quién vale la nota."""

    __tablename__ = "trabajo_practico_evaluacion_integrante"
    __table_args__ = (
        ForeignKeyConstraint(
            ["grupo_id", "entrega_id"],
            ["trabajo_practico_evaluacion.grupo_id", "trabajo_practico_evaluacion.entrega_id"],
        ),
    )

    grupo_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    entrega_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    estudiante_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, index=True
    )


class EvaluacionDocenteModel(Base):
    """Fila de `trabajo_practico_evaluacion_docente`: lo que evaluó un docente."""

    __tablename__ = "trabajo_practico_evaluacion_docente"
    __table_args__ = (
        ForeignKeyConstraint(
            ["grupo_id", "entrega_id"],
            ["trabajo_practico_evaluacion.grupo_id", "trabajo_practico_evaluacion.entrega_id"],
        ),
    )

    grupo_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    entrega_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    docente_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    observacion: Mapped[str] = mapped_column(String(2000), nullable=False)
    confirmada: Mapped[bool] = mapped_column(Boolean, nullable=False)
    conto_al_cerrar: Mapped[bool] = mapped_column(Boolean, nullable=False)
    valores: Mapped[list[ValorModel]] = relationship(cascade="all, delete-orphan", lazy="selectin")


class ValorModel(Base):
    """Fila de `trabajo_practico_evaluacion_valor`: cómo calificó un docente un criterio.

    Se borra con su criterio: editar una rúbrica que no quedó fija borra lo marcado con ella.
    """

    __tablename__ = "trabajo_practico_evaluacion_valor"
    __table_args__ = (
        ForeignKeyConstraint(
            ["grupo_id", "entrega_id", "docente_id"],
            [
                "trabajo_practico_evaluacion_docente.grupo_id",
                "trabajo_practico_evaluacion_docente.entrega_id",
                "trabajo_practico_evaluacion_docente.docente_id",
            ],
        ),
    )

    grupo_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    entrega_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    docente_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    criterio_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("trabajo_practico_criterio.id", ondelete="CASCADE"),
        primary_key=True,
        index=True,
    )
    valor: Mapped[str] = mapped_column(String(20), nullable=False)


class HistorialDeEvaluacionModel(Base):
    """Fila de `trabajo_practico_evaluacion_historial`. Solo se agregan."""

    __tablename__ = "trabajo_practico_evaluacion_historial"
    __table_args__ = (
        ForeignKeyConstraint(
            ["grupo_id", "entrega_id"],
            ["trabajo_practico_evaluacion.grupo_id", "trabajo_practico_evaluacion.entrega_id"],
        ),
        Index("ix_trabajo_practico_evaluacion_historial", "grupo_id", "entrega_id"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    grupo_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    entrega_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    hecho: Mapped[str] = mapped_column(String(50), nullable=False)
    criterio_id: Mapped[uuid.UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("trabajo_practico_criterio.id"), nullable=True
    )
    anterior: Mapped[str] = mapped_column(String(2000), nullable=False)
    nuevo: Mapped[str] = mapped_column(String(2000), nullable=False)
    nota: Mapped[Decimal | None] = mapped_column(Numeric(4, 2), nullable=True)
    docente_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class FinalModel(Base):
    """Fila de `trabajo_practico_final`: la que se bloquea para cargar la entrega final."""

    __tablename__ = "trabajo_practico_final"

    grupo_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("trabajo_practico_grupo.id"), primary_key=True
    )
    estado: Mapped[str] = mapped_column(String(20), nullable=False)
    material: Mapped[str | None] = mapped_column(String(20), nullable=True)
    estudiantes: Mapped[list[FinalEstudianteModel]] = relationship(
        cascade="all, delete-orphan", lazy="selectin"
    )


class FinalEstudianteModel(Base):
    """Fila de `trabajo_practico_final_estudiante`: `nota` es la que quedó al cerrar."""

    __tablename__ = "trabajo_practico_final_estudiante"

    grupo_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("trabajo_practico_final.grupo_id"), primary_key=True
    )
    estudiante_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, index=True
    )
    ausente: Mapped[bool] = mapped_column(Boolean, nullable=False)
    nota: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    orales: Mapped[list[OralModel]] = relationship(cascade="all, delete-orphan", lazy="selectin")


class OralModel(Base):
    """Fila de `trabajo_practico_final_oral`: la nota que puso un docente a un estudiante."""

    __tablename__ = "trabajo_practico_final_oral"
    __table_args__ = (
        ForeignKeyConstraint(
            ["grupo_id", "estudiante_id"],
            [
                "trabajo_practico_final_estudiante.grupo_id",
                "trabajo_practico_final_estudiante.estudiante_id",
            ],
        ),
        CheckConstraint("nota BETWEEN 1 AND 10", name="ck_trabajo_practico_final_oral_nota"),
    )

    grupo_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    estudiante_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    docente_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True)
    nota: Mapped[int] = mapped_column(SmallInteger, nullable=False)


class HistorialFinalModel(Base):
    """Fila de `trabajo_practico_final_historial`. Solo se agregan."""

    __tablename__ = "trabajo_practico_final_historial"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    grupo_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("trabajo_practico_final.grupo_id"),
        nullable=False,
        index=True,
    )
    hecho: Mapped[str] = mapped_column(String(50), nullable=False)
    estudiante_id: Mapped[uuid.UUID | None] = mapped_column(PGUUID(as_uuid=True), nullable=True)
    anterior: Mapped[str] = mapped_column(String(20), nullable=False)
    nuevo: Mapped[str] = mapped_column(String(20), nullable=False)
    docente_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
