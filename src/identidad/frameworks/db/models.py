"""Modelos ORM (SQLAlchemy) del BC Identidad."""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Table,
)
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.shared.frameworks.db import Base

comision_docentes = Table(
    "comision_docentes",
    Base.metadata,
    Column("comision_id", PGUUID(as_uuid=True), ForeignKey("comision.id"), primary_key=True),
    Column("docente_id", PGUUID(as_uuid=True), ForeignKey("docente.id"), primary_key=True),
)


class UsuarioModel(Base):
    """Fila de la tabla `usuario`."""

    __tablename__ = "usuario"

    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    nombre: Mapped[str] = mapped_column(String(200), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    bloqueada: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    intentos_fallidos_login: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    intentos_fallidos_password: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    creado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    deshabilitada: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    bloqueada_hasta: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class AdministradorModel(Base):
    """Fila de la tabla `administrador`, marca de perfil sobre `usuario`."""

    __tablename__ = "administrador"

    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("usuario.id"), primary_key=True
    )


class DocenteModel(Base):
    """Fila de la tabla `docente`, marca de perfil sobre `usuario`."""

    __tablename__ = "docente"

    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("usuario.id"), primary_key=True
    )


class EstudianteModel(Base):
    """Fila de la tabla `estudiante`, marca de perfil sobre `usuario`."""

    __tablename__ = "estudiante"

    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("usuario.id"), primary_key=True
    )


class InscripcionModel(Base):
    """Fila de `inscripcion`: un estudiante en una comisión, activa o de baja (`ADR-042`)."""

    __tablename__ = "inscripcion"
    __table_args__ = (Index("ix_inscripcion_comision_id", "comision_id"),)

    estudiante_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("estudiante.id", ondelete="CASCADE"), primary_key=True
    )
    comision_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("comision.id"), primary_key=True
    )
    estado: Mapped[str] = mapped_column(String(20), nullable=False)
    inscripta_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    baja_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    baja_por: Mapped[uuid.UUID | None] = mapped_column(PGUUID(as_uuid=True), nullable=True)


class ComisionModel(Base):
    """Fila de la tabla `comision`, con sus docentes asignados vía `comision_docentes`."""

    __tablename__ = "comision"

    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    materia_id: Mapped[uuid.UUID] = mapped_column(PGUUID(as_uuid=True), nullable=False)
    horario: Mapped[str] = mapped_column(String(200), nullable=False)
    administrador_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("administrador.id"), nullable=False
    )
    activa: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    cerrada: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false"
    )
    cerrada_por: Mapped[uuid.UUID | None] = mapped_column(PGUUID(as_uuid=True), nullable=True)
    cerrada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    reabierta_por: Mapped[uuid.UUID | None] = mapped_column(PGUUID(as_uuid=True), nullable=True)
    reabierta_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    docentes: Mapped[list[DocenteModel]] = relationship(secondary=comision_docentes)


class InvitacionModel(Base):
    """Fila de la tabla `invitacion`, emitida por un Docente para una Comisión."""

    __tablename__ = "invitacion"

    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    comision_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("comision.id"), nullable=False
    )
    docente_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("docente.id"), nullable=False
    )
    token: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    generada_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expira_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    usada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    grupal: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default="false"
    )
    usos: Mapped[int] = mapped_column(Integer, nullable=False, default=0, server_default="0")
    revocada_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class TokenRecuperacionPasswordModel(Base):
    """Fila de la tabla `token_recuperacion_password` (`US-ADJ-38`)."""

    __tablename__ = "token_recuperacion_password"

    id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    usuario_id: Mapped[uuid.UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("usuario.id"), nullable=False
    )
    token: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    generado_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expira_en: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    usado_en: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
