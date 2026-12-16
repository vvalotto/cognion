"""Headers de autorización para los steps BDD de Actividad Evaluativa (`US-3.1.2`/`US-3.1.3`)."""

from __future__ import annotations

import uuid

from sqlalchemy import text

from src.identidad.entities.comision import Comision
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.repositories.comision_repository import (
    SQLAlchemyComisionRepository,
)
from src.identidad.frameworks.repositories.usuario_repository import (
    SQLAlchemyUsuarioRepository,
)
from src.identidad.frameworks.security.password_hasher import BcryptPasswordHasher
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import unidad_de_trabajo
from src.shared.frameworks.security.jwt_pyjwt import PyJWTIssuer
from tests._estudiantes import estudiante_en, guardar_usuario


def docente_headers() -> dict[str, str]:
    jwt_vo = PyJWTIssuer().emitir(uuid.uuid4(), TipoPerfil.DOCENTE)
    return {"Authorization": f"Bearer {jwt_vo.token}"}


async def crear_docente() -> tuple[str, dict[str, str]]:
    """Crea un `Usuario` real con rol Docente y devuelve su id y sus headers de JWT.

    `Comision.actualizar()` exige una fila `DocenteModel` real para persistir una asignación
    (relación ORM, no INSERT directo) — a diferencia de `docente_headers()`, este id debe
    existir de verdad en la BD para poder asignarlo con `asignar_docente_a_comision` (`US-ADJ-57`).
    """
    async with unidad_de_trabajo() as session:
        docente = Usuario.crear(
            "Docente",
            f"docente.{uuid.uuid4()}@fiuner.edu.ar",
            BcryptPasswordHasher().hash("x"),
            TipoPerfil.DOCENTE,
        )
        await SQLAlchemyUsuarioRepository(session).guardar(docente)

    jwt_vo = PyJWTIssuer().emitir(docente.id, TipoPerfil.DOCENTE)
    return str(docente.id), {"Authorization": f"Bearer {jwt_vo.token}"}


async def asignar_docente_a_comision(comision_id: str, docente_id: str) -> None:
    """Asigna un `docente_id` real (`crear_docente`) a una Comisión ya persistida (`US-ADJ-57`)."""
    async with unidad_de_trabajo() as session:
        comision_repo = SQLAlchemyComisionRepository(session)
        comision = await comision_repo.obtener_por_id(uuid.UUID(comision_id))
        assert comision is not None
        comision.asignar_docente(uuid.UUID(docente_id))
        await comision_repo.actualizar(comision)


async def docente_asignado_a_materia(materia_id: str) -> tuple[str, dict[str, str]]:
    """Crea un Docente real, una Comisión de `materia_id` y lo asigna (`US-ADJ-57`).

    Combina `crear_docente` + `asignar_docente_a_comision` para el caso común de los helpers
    de seed que solo necesitan un Docente autorizado para cargar preguntas en una materia
    nueva, sin que a esa Comisión le importe después ningún otro dato (horario, admin dueño).
    """
    async with unidad_de_trabajo() as session:
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        hasher = BcryptPasswordHasher()

        admin = Usuario.crear(
            "Admin",
            f"admin.{uuid.uuid4()}@fiuner.edu.ar",
            hasher.hash("x"),
            TipoPerfil.ADMINISTRADOR,
        )
        await usuario_repo.guardar(admin)
        docente = Usuario.crear(
            "Docente", f"docente.{uuid.uuid4()}@fiuner.edu.ar", hasher.hash("x"), TipoPerfil.DOCENTE
        )
        await usuario_repo.guardar(docente)

        comision = Comision.crear(uuid.UUID(materia_id), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        comision.asignar_docente(docente.id)
        await comision_repo.actualizar(comision)

    jwt_vo = PyJWTIssuer().emitir(docente.id, TipoPerfil.DOCENTE)
    return str(docente.id), {"Authorization": f"Bearer {jwt_vo.token}"}


def admin_headers() -> dict[str, str]:
    jwt_vo = PyJWTIssuer().emitir(uuid.uuid4(), TipoPerfil.ADMINISTRADOR)
    return {"Authorization": f"Bearer {jwt_vo.token}"}


async def _comision_de_la_ultima_actividad(session) -> uuid.UUID | None:
    """Una comisión de la última actividad creada, si hay (`US-RT-02`).

    Una actividad solo la rinden los estudiantes de sus comisiones: los steps viejos crean al
    estudiante *después* de la actividad, así que se lo pone en una de las suyas.
    """
    fila = await session.execute(
        text(
            "SELECT payload -> 'comisiones_ids' ->> 0 FROM events "
            "WHERE aggregate_type = 'ActividadEvaluativaPeriodoAbierto' "
            "AND event_type = 'ActividadEvaluativaCreada' ORDER BY occurred_at DESC LIMIT 1"
        )
    )
    valor = fila.scalar_one_or_none()
    return uuid.UUID(valor) if valor else None


async def crear_estudiante() -> tuple[str, dict[str, str]]:
    """Crea un `Usuario` real con rol Estudiante y devuelve su id y sus headers de JWT.

    `IniciarEvaluacionUseCase` valida al estudiante contra BC Identidad (`EstudianteConsultaPort`)
    — a diferencia de `docente_headers`, este `estudiante_id` debe existir de verdad en la BD.
    """
    async with unidad_de_trabajo() as session:
        hasher = BcryptPasswordHasher()
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)

        comision_id = await _comision_de_la_ultima_actividad(session)
        if comision_id is None:
            admin = Usuario.crear(
                "Admin",
                f"admin.{uuid.uuid4()}@fiuner.edu.ar",
                hasher.hash("x"),
                TipoPerfil.ADMINISTRADOR,
            )
            await usuario_repo.guardar(admin)
            comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
            await comision_repo.guardar(comision)
            comision_id = comision.id

        estudiante = estudiante_en(
            "Estudiante", f"estudiante.{uuid.uuid4()}@fiuner.edu.ar", hasher.hash("x"), comision_id
        )
        await guardar_usuario(usuario_repo, estudiante)

    jwt_vo = PyJWTIssuer().emitir(estudiante.id, TipoPerfil.ESTUDIANTE)
    return str(estudiante.id), {"Authorization": f"Bearer {jwt_vo.token}"}


async def crear_estudiante_de_materia(materia_id: str) -> tuple[str, dict[str, str]]:
    """Como `crear_estudiante()`, pero con `Comision.materia_id` apuntando a una materia real.

    `ListarMateriasDelEstudianteUseCase` (`US-3.4.5`) resuelve esa materia vía `MateriaPort` —
    a diferencia de `IniciarEvaluacionUseCase`, no alcanza con un id aleatorio.
    """
    async with unidad_de_trabajo() as session:
        hasher = BcryptPasswordHasher()
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)

        admin = Usuario.crear(
            "Admin",
            f"admin.{uuid.uuid4()}@fiuner.edu.ar",
            hasher.hash("x"),
            TipoPerfil.ADMINISTRADOR,
        )
        await usuario_repo.guardar(admin)
        comision = Comision.crear(uuid.UUID(materia_id), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)

        estudiante = estudiante_en(
            "Estudiante", f"estudiante.{uuid.uuid4()}@fiuner.edu.ar", hasher.hash("x"), comision.id
        )
        await guardar_usuario(usuario_repo, estudiante)

    jwt_vo = PyJWTIssuer().emitir(estudiante.id, TipoPerfil.ESTUDIANTE)
    return str(estudiante.id), {"Authorization": f"Bearer {jwt_vo.token}"}
