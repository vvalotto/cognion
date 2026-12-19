"""Schemas Pydantic de request/response de la API del BC Identidad."""

from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

from src.shared.entities.tipo_perfil import TipoPerfil


class CrearUsuarioRequest(BaseModel):
    """Body de la request de alta de usuario."""

    nombre: str = Field(..., min_length=1, max_length=200)
    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=8)
    perfil: TipoPerfil


class UsuarioResponse(BaseModel):
    """Representación de un usuario devuelta por la API."""

    id: UUID
    nombre: str
    email: str
    perfil: TipoPerfil


class CuentaResponse(BaseModel):
    """Representación de una cuenta en el listado administrativo (`US-2.2.2`)."""

    id: UUID
    nombre: str
    email: str
    perfil: TipoPerfil
    bloqueada: bool
    deshabilitada: bool


class CuentasPaginadasResponse(BaseModel):
    """Página de cuentas junto con el total que matchea los filtros (`US-ADJ-05`)."""

    cuentas: list[CuentaResponse]
    total: int


class CuentaDetalleResponse(BaseModel):
    """Detalle completo de una cuenta puntual (`US-2.2.3`)."""

    id: UUID
    nombre: str
    email: str
    perfil: TipoPerfil
    bloqueada: bool
    creado_en: datetime
    comision_id: UUID | None
    deshabilitada: bool


class ResetearPasswordRequest(BaseModel):
    """Body de la request de reseteo de contraseña de una cuenta (`US-2.2.4`)."""

    password_nueva: str = Field(..., min_length=8)


class EditarCuentaRequest(BaseModel):
    """Body de la request de corrección de nombre/email de una cuenta existente."""

    nombre: str = Field(..., min_length=1, max_length=200)
    email: str = Field(..., min_length=1, max_length=255)


class CambiarPasswordRequest(BaseModel):
    """Body de la request de cambio de la propia contraseña (`US-2.2.5`)."""

    password_actual: str
    password_nueva: str = Field(..., min_length=8)


class CrearComisionRequest(BaseModel):
    """Body de la request de alta de comisión."""

    materia_id: UUID
    horario: str = Field(..., min_length=1, max_length=200)
    administrador_id: UUID


class ComisionResponse(BaseModel):
    """Representación de una comisión devuelta por la API."""

    id: UUID
    materia_id: UUID
    horario: str
    administrador_id: UUID
    docentes_asignados: list[UUID]
    activa: bool
    cerrada: bool
    cerrada_por: UUID | None
    cerrada_en: datetime | None
    reabierta_por: UUID | None
    reabierta_en: datetime | None
    cerrada_por_nombre: str | None = None
    reabierta_por_nombre: str | None = None


class ComisionResumenResponse(BaseModel):
    """Representación de una comisión para selectores.

    También usada por el listado de gestión del Administrador (`docentes_asignados`,
    `US-ADJ-23`) — antes solo (`US-4.2.2`).
    """

    id: UUID
    horario: str
    docentes_asignados: list[UUID]
    activa: bool
    cerrada: bool


class EstudianteResumenResponse(BaseModel):
    """Representación mínima de un Estudiante para selectores (`US-4.2.2`)."""

    id: UUID
    nombre: str


class AsignarDocenteRequest(BaseModel):
    """Body de la request de asignación de un docente a una comisión."""

    docente_id: UUID


class EditarComisionRequest(BaseModel):
    """Body de la request de corrección del horario de una comisión existente."""

    horario: str = Field(..., min_length=1, max_length=200)


class GenerarInvitacionRequest(BaseModel):
    """Body de la request de generación de una invitación.

    `email_destinatario` es opcional desde `US-ADJ-26`: si no se envía, el use case omite el
    envío de email y la invitación solo sirve para compartir el link manualmente.
    """

    docente_id: UUID
    email_destinatario: str | None = Field(None, min_length=3, max_length=255)


class InvitacionResponse(BaseModel):
    """Representación de una invitación devuelta por la API."""

    id: UUID
    comision_id: UUID
    docente_id: UUID
    expira_en: datetime
    token: str


class GenerarInvitacionGrupalRequest(BaseModel):
    """Body de la generación de un link grupal; el dominio valida la duración (`US-ADJ-67`)."""

    duracion_minutos: int = 60


class InvitacionGrupalResponse(BaseModel):
    """Link grupal recién generado (`US-ADJ-67`)."""

    id: UUID
    comision_id: UUID
    expira_en: datetime
    token: str


class InvitacionGrupalEstadoResponse(BaseModel):
    """Estado del último link grupal; el `token` solo viaja si está vigente (`US-ADJ-67`)."""

    id: UUID
    estado: str
    token: str | None
    generada_en: datetime
    expira_en: datetime
    usos: int


class InvitacionPreviewResponse(BaseModel):
    """Vista previa de una invitación vigente, sin datos sensibles (`US-ADJ-08`)."""

    materia: str
    horario: str


class RegistrarEstudianteRequest(BaseModel):
    """Body de la request de registro de un Estudiante vía invitación."""

    token: str = Field(..., min_length=1)
    nombre: str = Field(..., min_length=1, max_length=200)
    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=8)


class RegistroResponse(BaseModel):
    """Representación del Estudiante registrado devuelta por la API."""

    id: UUID
    nombre: str
    email: str
    comision_id: UUID
    materia: str


class AutoregistrarDocenteRequest(BaseModel):
    """Body de la request de autoregistro de un Docente (`US-ADJ-41`)."""

    nombre: str = Field(..., min_length=1, max_length=200)
    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=8)


class AutoregistroResponse(BaseModel):
    """Representación del Usuario autoregistrado devuelta por la API."""

    id: UUID
    nombre: str
    email: str
    tipo_perfil: str


class AutoregistrarEstudianteRequest(BaseModel):
    """Body de la request de autoregistro de un Estudiante (`US-ADJ-42`, `US-13.2.1`)."""

    nombre: str = Field(..., min_length=1, max_length=200)
    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=8)


class LoginRequest(BaseModel):
    """Body de la request de autenticación."""

    email: str = Field(..., min_length=3, max_length=255)
    password: str = Field(..., min_length=1)


class LoginResponse(BaseModel):
    """JWT emitido tras una autenticación exitosa (RF-02)."""

    access_token: str
    token_type: str = "bearer"
    rol: TipoPerfil
    expira_en: datetime


class MateriaEstudianteResponse(BaseModel):
    """Materia de la comisión del Estudiante autenticado, devuelta por la API (RF-11)."""

    id: UUID
    nombre: str


class ComisionParaEstudianteResponse(BaseModel):
    """Una comisión abierta tal como la ve el Estudiante (`US-13.2.2`)."""

    id: UUID
    materia_id: UUID
    materia: str
    horario: str
    docentes: list[str]
    ya_cursa_la_materia: bool


class CursadaAnteriorResponse(BaseModel):
    """Una comisión que el Estudiante dejó o que ya no está abierta (`US-13.2.3`)."""

    id: UUID
    materia_id: UUID
    materia: str
    horario: str
    docentes: list[str]
    motivo: Literal["cerrada", "la_dejaste", "de_baja"]
    fecha: datetime | None


class ComisionesParaEstudianteResponse(BaseModel):
    """Lo que cursa el Estudiante, en qué se puede anotar y sus cursadas anteriores."""

    cursando: list[ComisionParaEstudianteResponse]
    abiertas: list[ComisionParaEstudianteResponse]
    anteriores: list[CursadaAnteriorResponse]


class AnotarseRequest(BaseModel):
    """Body para anotarse en una comisión; el Estudiante sale del token."""

    comision_id: UUID


class InscripcionResponse(BaseModel):
    """Comisión en la que el Estudiante quedó anotado."""

    comision_id: UUID


class SolicitarRecuperacionPasswordRequest(BaseModel):
    """Body de la request de solicitud de recuperación de contraseña (`US-ADJ-38`)."""

    email: str = Field(..., min_length=3, max_length=255)


class SolicitarRecuperacionPasswordResponse(BaseModel):
    """Respuesta genérica de la solicitud — igual exista o no la cuenta (INV-ID-17)."""

    mensaje: str = (
        "Si el email ingresado corresponde a una cuenta, te enviamos un link de recuperación."
    )


class ConfirmarRecuperacionPasswordRequest(BaseModel):
    """Body de la request de confirmación de una contraseña nueva (`US-ADJ-39`)."""

    token: str = Field(..., min_length=1)
    password_nueva: str = Field(..., min_length=12)


class ConfirmarRecuperacionPasswordResponse(BaseModel):
    """Respuesta de éxito del canje de token por una contraseña nueva."""

    mensaje: str = "Tu contraseña fue actualizada correctamente."
