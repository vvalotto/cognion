"""Presenters de Identidad (`ADR-031`): entidades y resultados -> tipos de salida de la API.

Los `dataclass` de salida tienen los mismos campos que los esquemas de `frameworks/api/schemas.py`;
FastAPI los valida contra el `response_model` sin código extra. Sin Pydantic ni FastAPI.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from src.identidad.entities.comision import Comision
from src.identidad.entities.comision_con_nombres import ComisionConNombres
from src.identidad.entities.ports.comision_query_port import EstudianteResumen
from src.identidad.entities.resultado_paginado_cuentas import ResultadoPaginadoCuentas
from src.identidad.entities.usuario import Usuario
from src.identidad.use_cases.listar_materias_del_estudiante import MateriaEstudianteResumen
from src.shared.entities.jwt import JWT
from src.shared.entities.tipo_perfil import TipoPerfil


@dataclass(frozen=True)
class UsuarioSalida:
    """Un usuario recién creado."""

    id: UUID
    nombre: str
    email: str
    perfil: TipoPerfil


@dataclass(frozen=True)
class CuentaSalida:
    """Una cuenta del listado de gestión."""

    id: UUID
    nombre: str
    email: str
    perfil: TipoPerfil
    bloqueada: bool
    deshabilitada: bool


@dataclass(frozen=True)
class CuentasPaginadasSalida:
    """Una página de cuentas con el total que cumple los filtros."""

    cuentas: list[CuentaSalida]
    total: int


@dataclass(frozen=True)
class CuentaDetalleSalida:
    """El detalle de una cuenta."""

    id: UUID
    nombre: str
    email: str
    perfil: TipoPerfil
    bloqueada: bool
    creado_en: datetime
    comision_id: UUID | None
    deshabilitada: bool


@dataclass(frozen=True)
class ComisionSalida:
    """Una comisión."""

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


@dataclass(frozen=True)
class ComisionResumenSalida:
    """Una comisión en el listado de una materia."""

    id: UUID
    horario: str
    docentes_asignados: list[UUID]
    activa: bool
    cerrada: bool


@dataclass(frozen=True)
class EstudianteResumenSalida:
    """Un estudiante del roster de una comisión."""

    id: UUID
    nombre: str


@dataclass(frozen=True)
class AutoregistroSalida:
    """Un usuario recién autoregistrado."""

    id: UUID
    nombre: str
    email: str
    tipo_perfil: str


@dataclass(frozen=True, kw_only=True)
class LoginSalida:
    """El resultado de iniciar sesión."""

    access_token: str
    token_type: str = "bearer"
    rol: TipoPerfil
    expira_en: datetime


@dataclass(frozen=True)
class MateriaEstudianteSalida:
    """Una materia de la comisión del Estudiante."""

    id: UUID
    nombre: str


def presentar_usuario(usuario: Usuario) -> UsuarioSalida:
    """Arma la salida de un usuario recién creado."""
    return UsuarioSalida(
        id=usuario.id, nombre=usuario.nombre, email=usuario.email, perfil=usuario.tipo_perfil
    )


def presentar_cuentas_paginadas(resultado: ResultadoPaginadoCuentas) -> CuentasPaginadasSalida:
    """Arma una página de cuentas."""
    return CuentasPaginadasSalida(
        cuentas=[
            CuentaSalida(
                id=u.id,
                nombre=u.nombre,
                email=u.email,
                perfil=u.tipo_perfil,
                bloqueada=u.bloqueada,
                deshabilitada=u.deshabilitada,
            )
            for u in resultado.cuentas
        ],
        total=resultado.total,
    )


def presentar_cuenta_detalle(usuario: Usuario) -> CuentaDetalleSalida:
    """Arma el detalle de una cuenta; `comision_id` solo existe para los Estudiantes."""
    return CuentaDetalleSalida(
        id=usuario.id,
        nombre=usuario.nombre,
        email=usuario.email,
        perfil=usuario.tipo_perfil,
        bloqueada=usuario.bloqueada,
        creado_en=usuario.creado_en,
        comision_id=usuario.comision_vigente_id,
        deshabilitada=usuario.deshabilitada,
    )


def presentar_comision(comision: Comision) -> ComisionSalida:
    """Arma la salida de una comisión, sin los nombres de quien la cerró o reabrió."""
    return presentar_comision_con_nombres(ComisionConNombres(comision, None, None))


def presentar_comision_con_nombres(detalle: ComisionConNombres) -> ComisionSalida:
    """Arma la salida de una comisión con los nombres de quien la cerró y reabrió (`US-MF-04a`)."""
    comision = detalle.comision
    return ComisionSalida(
        id=comision.id,
        materia_id=comision.materia_id,
        horario=comision.horario,
        administrador_id=comision.administrador_id,
        docentes_asignados=comision.docentes_asignados,
        activa=comision.activa,
        cerrada=comision.cerrada,
        cerrada_por=comision.cerrada_por,
        cerrada_en=comision.cerrada_en,
        reabierta_por=comision.reabierta_por,
        reabierta_en=comision.reabierta_en,
        cerrada_por_nombre=detalle.cerrada_por_nombre,
        reabierta_por_nombre=detalle.reabierta_por_nombre,
    )


def presentar_comisiones_resumen(comisiones: list[Comision]) -> list[ComisionResumenSalida]:
    """Arma el listado de comisiones de una materia."""
    return [
        ComisionResumenSalida(
            id=c.id,
            horario=c.horario,
            docentes_asignados=c.docentes_asignados,
            activa=c.activa,
            cerrada=c.cerrada,
        )
        for c in comisiones
    ]


def presentar_estudiantes(estudiantes: list[EstudianteResumen]) -> list[EstudianteResumenSalida]:
    """Arma el roster de una comisión."""
    return [EstudianteResumenSalida(id=e.id, nombre=e.nombre) for e in estudiantes]


def presentar_autoregistro(usuario: Usuario) -> AutoregistroSalida:
    """Arma la salida del autoregistro de un usuario."""
    return AutoregistroSalida(
        id=usuario.id,
        nombre=usuario.nombre,
        email=usuario.email,
        tipo_perfil=usuario.tipo_perfil.value,
    )


def presentar_login(jwt: JWT) -> LoginSalida:
    """Arma el resultado de iniciar sesión."""
    return LoginSalida(access_token=jwt.token, rol=jwt.rol, expira_en=jwt.expira_en)


def presentar_materias_estudiante(
    materias: list[MateriaEstudianteResumen],
) -> list[MateriaEstudianteSalida]:
    """Arma las materias del Estudiante."""
    return [MateriaEstudianteSalida(id=m.id, nombre=m.nombre) for m in materias]
