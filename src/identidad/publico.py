"""Interfaz pública de Identidad (`ADR-033`, `US-12.4.2`).

Lo único de este contexto que otros pueden importar. Separada en dos temas (`ADR-034`): las
comisiones y las cuentas. Cada clase recibe la sesión, arma por dentro lo que necesita y entrega
solo tipos propios: cambiar entidades o repositorios de Identidad no obliga a cambiar a quien
consulta mientras esta interfaz se mantenga. Lo que no existe se devuelve como `None`, lista vacía
o `False`; qué significa lo decide el consumidor.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from src.identidad.frameworks.repositories.comision_query_repository import (
    SQLAlchemyComisionQueryRepository,
)
from src.identidad.frameworks.repositories.comision_repository import (
    SQLAlchemyComisionRepository,
)
from src.identidad.frameworks.repositories.cuenta_activa_query_repository import (
    SQLAlchemyCuentaActivaQueryRepository,
)
from src.identidad.frameworks.repositories.inscripciones_query import (
    comisiones_del_docente_en,
    docentes_de,
    inscripciones_de,
)
from src.identidad.frameworks.repositories.nombre_usuario_query_repository import (
    SQLAlchemyNombreUsuarioQueryRepository,
)
from src.identidad.frameworks.repositories.usuario_repository import (
    SQLAlchemyUsuarioRepository,
)
from src.shared.entities.tipo_perfil import TipoPerfil


@dataclass(frozen=True)
class ComisionPublicada:
    """Una comisión: identificador, horario y si está cerrada."""

    id: UUID
    horario: str
    cerrada: bool = False


@dataclass(frozen=True)
class CierrePublicado:
    """Estado de cierre de una comisión (`US-MF-04b`): cuándo y quién la cerró, o `None`."""

    comision_id: UUID
    materia_id: UUID
    horario: str
    cerrada_en: datetime | None
    cerrada_por_nombre: str | None


@dataclass(frozen=True)
class EstadoPublicado:
    """Una comisión con su materia, si está activa y si está cerrada (`US-14.1.1`)."""

    comision_id: UUID
    materia_id: UUID
    horario: str
    activa: bool
    cerrada: bool


@dataclass(frozen=True)
class EstudiantePublicado:
    """Un estudiante: identificador y nombre."""

    id: UUID
    nombre: str


@dataclass(frozen=True)
class DocentePublicado:
    """Un docente: identificador y nombre (`US-14.1.2`)."""

    id: UUID
    nombre: str


@dataclass(frozen=True)
class CuentaPublicada:
    """Una cuenta con lo necesario para identificarla en un documento: nombre y email."""

    id: UUID
    nombre: str
    email: str


@dataclass(frozen=True)
class InscripcionPublicada:
    """Una inscripción de un estudiante, activa o dada de baja (`US-13.1.2`)."""

    comision_id: UUID
    materia_id: UUID
    activa: bool
    abierta: bool


@dataclass(frozen=True)
class DestinatarioPublicado:
    """Un estudiante con el email al que se le puede escribir."""

    id: UUID
    nombre: str
    email: str


class ComisionesDeIdentidad:
    """Consultas sobre las comisiones y quiénes están asignados a ellas."""

    def __init__(self, session: AsyncSession) -> None:
        """Usa la sesión del consumidor."""
        self._comisiones = SQLAlchemyComisionRepository(session)
        self._session = session
        self._consultas = SQLAlchemyComisionQueryRepository(session)
        self._nombres = SQLAlchemyNombreUsuarioQueryRepository(session)

    async def materia_de(self, comision_id: UUID) -> UUID | None:
        """Materia de la comisión (aunque esté deshabilitada), o `None` si no existe."""
        comision = await self._comisiones.obtener_por_id(comision_id)
        return None if comision is None else comision.materia_id

    async def horario_de(self, comision_id: UUID) -> str | None:
        """Horario de la comisión (aunque esté deshabilitada), o `None` si no existe."""
        comision = await self._comisiones.obtener_por_id(comision_id)
        return None if comision is None else comision.horario

    async def esta_cerrada(self, comision_id: UUID) -> bool:
        """Si la comisión está cerrada (`US-MF-04a`); `False` si está abierta o no existe."""
        comision = await self._comisiones.obtener_por_id(comision_id)
        return comision is not None and comision.cerrada

    async def cierre_de(self, comision_id: UUID) -> CierrePublicado | None:
        """Estado de cierre de la comisión (`US-MF-04b`), o `None` si no existe."""
        comision = await self._comisiones.obtener_por_id(comision_id)
        if comision is None:
            return None
        quien = None
        if comision.cerrada and comision.cerrada_por is not None:
            nombres = await self._nombres.obtener_nombres([comision.cerrada_por])
            quien = nombres.get(comision.cerrada_por)
        en = comision.cerrada_en if comision.cerrada else None
        return CierrePublicado(comision.id, comision.materia_id, comision.horario, en, quien)

    async def de_la_materia(self, materia_id: UUID) -> list[ComisionPublicada]:
        """Comisiones activas de la materia; lista vacía si no tiene."""
        comisiones = await self._consultas.listar_comisiones_por_materia(materia_id)
        return [ComisionPublicada(c.id, c.horario, c.cerrada) for c in comisiones]

    async def estudiantes_de(self, comision_id: UUID) -> list[EstudiantePublicado]:
        """Estudiantes inscriptos en la comisión; lista vacía si no hay."""
        estudiantes = await self._consultas.listar_estudiantes(comision_id)
        return [EstudiantePublicado(e.id, e.nombre) for e in estudiantes]

    async def destinatarios_de(self, comision_id: UUID) -> list[DestinatarioPublicado]:
        """Estudiantes inscriptos en la comisión con su email; lista vacía si no hay."""
        estudiantes = await self._consultas.listar_estudiantes_con_email(comision_id)
        return [DestinatarioPublicado(e.id, e.nombre, e.email) for e in estudiantes]

    async def materia_tiene_comisiones(self, materia_id: UUID) -> bool:
        """Si existe alguna comisión de la materia, activa o no."""
        return await self._consultas.existe_comision_en_materia(materia_id)

    async def docente_esta_en_materia(self, docente_id: UUID, materia_id: UUID) -> bool:
        """Si el docente tiene al menos una comisión asignada en la materia."""
        return await self._consultas.docente_tiene_comision_en_materia(docente_id, materia_id)

    async def comisiones_del_docente(self, docente_id: UUID, materia_id: UUID) -> frozenset[UUID]:
        """Comisiones de la materia asignadas al docente, cerradas incluidas."""
        return await comisiones_del_docente_en(self._session, docente_id, materia_id)

    async def estudiante_estuvo_en(self, estudiante_id: UUID, comision_id: UUID) -> bool:
        """Si el estudiante tiene o tuvo una inscripción en la comisión."""
        filas = await inscripciones_de(self._session, estudiante_id)
        return any(comision == comision_id for comision, *_ in filas)

    async def docente_esta_en_comision(self, docente_id: UUID, comision_id: UUID) -> bool:
        """Si el docente está asignado a esa comisión."""
        return await self._consultas.docente_pertenece_a_comision(docente_id, comision_id)


class EstadoDeComisiones:
    """El estado de una comisión para decidir si admite cambios (`US-14.1.1`)."""

    def __init__(self, session: AsyncSession) -> None:
        """Usa la sesión del consumidor."""
        self._comisiones = SQLAlchemyComisionRepository(session)

    async def obtener(self, comision_id: UUID) -> EstadoPublicado | None:
        """La comisión con su estado (aunque esté deshabilitada), o `None` si no existe."""
        comision = await self._comisiones.obtener_por_id(comision_id)
        if comision is None:
            return None
        return EstadoPublicado(
            comision.id, comision.materia_id, comision.horario, comision.activa, comision.cerrada
        )


class ParticipantesDeComision:
    """Quiénes participan hoy de una comisión (`US-14.1.2`)."""

    def __init__(self, session: AsyncSession) -> None:
        """Usa la sesión del consumidor."""
        self._session = session

    async def estudiantes(self, comision_id: UUID) -> list[EstudiantePublicado]:
        """Estudiantes con la inscripción activa, por nombre; lista vacía si no hay."""
        estudiantes = await SQLAlchemyComisionQueryRepository(self._session).listar_estudiantes(
            comision_id
        )
        return [EstudiantePublicado(e.id, e.nombre) for e in estudiantes]

    async def docentes(self, comision_id: UUID) -> list[DocentePublicado]:
        """Docentes asignados con la cuenta habilitada, por nombre; lista vacía si no hay."""
        filas = await docentes_de(self._session, comision_id)
        return [DocentePublicado(docente, nombre) for docente, nombre in filas]


class CuentasDeIdentidad:
    """Consultas sobre las cuentas de usuario."""

    def __init__(self, session: AsyncSession) -> None:
        """Usa la sesión del consumidor."""
        self._session = session
        self._usuarios = SQLAlchemyUsuarioRepository(session)
        self._activas = SQLAlchemyCuentaActivaQueryRepository(session)
        self._nombres = SQLAlchemyNombreUsuarioQueryRepository(session)

    async def esta_activa(self, usuario_id: UUID) -> bool:
        """Si la cuenta existe y no está deshabilitada (el bloqueo temporal no la corta)."""
        return await self._activas.esta_activa(usuario_id)

    async def es_estudiante(self, usuario_id: UUID) -> bool:
        """Si el identificador es de una cuenta existente con perfil de estudiante."""
        usuario = await self._usuarios.obtener_por_id(usuario_id)
        return usuario is not None and usuario.tipo_perfil is TipoPerfil.ESTUDIANTE

    async def inscripciones_de(self, usuario_id: UUID) -> list[InscripcionPublicada]:
        """Inscripciones de la cuenta, activas y de baja; lista vacía si no tiene."""
        filas = await inscripciones_de(self._session, usuario_id)
        return [InscripcionPublicada(*fila) for fila in filas]

    async def datos_de(self, usuario_id: UUID) -> CuentaPublicada | None:
        """Nombre y email de la cuenta, o `None` si no existe."""
        usuario = await self._usuarios.obtener_por_id(usuario_id)
        if usuario is None:
            return None
        return CuentaPublicada(usuario.id, usuario.nombre, usuario.email)

    async def nombres(self, usuario_ids: list[UUID]) -> dict[UUID, str]:
        """Nombre de cada cuenta existente, en una sola consulta; las inexistentes no aparecen."""
        return await self._nombres.obtener_nombres(usuario_ids)
