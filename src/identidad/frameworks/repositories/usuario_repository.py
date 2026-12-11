"""Gateway SQLAlchemy que implementa `UsuarioRepositoryPort`."""

from __future__ import annotations

from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.identidad.entities.ports.usuario_repository_port import UsuarioRepositoryPort
from src.identidad.entities.usuario import (
    Administrador,
    Docente,
    Estudiante,
    Perfil,
    Usuario,
)
from src.identidad.frameworks.db.models import (
    AdministradorModel,
    DocenteModel,
    EstudianteModel,
    UsuarioModel,
)
from src.identidad.frameworks.repositories.email_unico import email_unico
from src.shared.entities.tipo_perfil import TipoPerfil

_MODEL_POR_PERFIL: dict[TipoPerfil, type[AdministradorModel | DocenteModel | EstudianteModel]] = {
    TipoPerfil.ADMINISTRADOR: AdministradorModel,
    TipoPerfil.DOCENTE: DocenteModel,
    TipoPerfil.ESTUDIANTE: EstudianteModel,
}

# Estudiante queda fuera: su constructor exige `comision_id`, que este dict no tiene forma de
# proveer — el caso Estudiante se resuelve aparte en `_resolver_perfil` (ver isinstance abajo).
_ENTITY_POR_PERFIL: dict[TipoPerfil, type[Administrador | Docente]] = {
    TipoPerfil.ADMINISTRADOR: Administrador,
    TipoPerfil.DOCENTE: Docente,
}


class SQLAlchemyUsuarioRepository(UsuarioRepositoryPort):
    """Persiste y recupera usuarios usando SQLAlchemy async."""

    def __init__(self, session: AsyncSession) -> None:
        """Recibe la sesión async a usar en las operaciones."""
        self._session = session

    async def existe_email(self, email: str) -> bool:
        """Indica si ya hay un usuario registrado con ese email."""
        resultado = await self._session.execute(
            select(UsuarioModel.id).where(UsuarioModel.email == email.strip().lower())
        )
        return resultado.scalar_one_or_none() is not None

    async def guardar(self, usuario: Usuario) -> None:
        """Guarda el usuario y su modelo de perfil; no confirma (lo hace la unidad de trabajo)."""
        async with email_unico(self._session, usuario.email):
            self._session.add(
                UsuarioModel(
                    id=usuario.id,
                    nombre=usuario.nombre,
                    email=usuario.email,
                    password_hash=usuario.password_hash,
                    creado_en=usuario.creado_en,
                )
            )
            # Flush intermedio: no hay `relationship()` declarada entre UsuarioModel y los
            # modelos de perfil, así que SQLAlchemy no infiere el orden de inserción a partir
            # de la FK — sin este flush, ambos inserts pueden viajar en el mismo batch y violar
            # la constraint si el perfil se ejecuta antes que el usuario.
            await self._session.flush()
            self._session.add(self._perfil_model(usuario))
            await self._session.flush()

    async def actualizar(self, usuario: Usuario) -> None:
        """Guarda `nombre`, `email`, `password_hash`, `bloqueada`, `deshabilitada` y contadores."""
        usuario_model = await self._session.get(UsuarioModel, usuario.id)
        if usuario_model is None:
            return
        usuario_model.nombre = usuario.nombre
        usuario_model.email = usuario.email
        usuario_model.password_hash = usuario.password_hash
        usuario_model.bloqueada = usuario.bloqueada
        usuario_model.deshabilitada = usuario.deshabilitada
        usuario_model.bloqueada_hasta = usuario.bloqueada_hasta
        usuario_model.intentos_fallidos_login = usuario.intentos_fallidos_login
        usuario_model.intentos_fallidos_password = usuario.intentos_fallidos_password
        await self._session.flush()

    async def contar_administradores_operativos(self, excluyendo: UUID | None = None) -> int:
        """Cuenta los Administradores ni deshabilitados ni bloqueados."""
        consulta = (
            select(func.count())
            .select_from(UsuarioModel)
            .join(AdministradorModel, AdministradorModel.id == UsuarioModel.id)
            .where(UsuarioModel.deshabilitada.is_(False), UsuarioModel.bloqueada.is_(False))
        )
        if excluyendo is not None:
            consulta = consulta.where(UsuarioModel.id != excluyendo)
        resultado = await self._session.execute(consulta)
        return int(resultado.scalar_one())

    async def eliminar(self, usuario_id: UUID) -> None:
        """Borra físicamente un usuario sin datos asociados, junto con su fila de perfil."""
        for model_cls in _MODEL_POR_PERFIL.values():
            perfil_model = await self._session.get(model_cls, usuario_id)
            if perfil_model is not None:
                await self._session.delete(perfil_model)
                break
        usuario_model = await self._session.get(UsuarioModel, usuario_id)
        if usuario_model is not None:
            await self._session.delete(usuario_model)
        await self._session.flush()

    @staticmethod
    def _perfil_model(usuario: Usuario) -> AdministradorModel | DocenteModel | EstudianteModel:
        """Construye el modelo de perfil correspondiente al usuario."""
        if isinstance(usuario.perfil, Estudiante):
            return EstudianteModel(id=usuario.id, comision_id=usuario.perfil.comision_id)
        return _MODEL_POR_PERFIL[usuario.tipo_perfil](id=usuario.id)

    async def obtener_por_id(self, usuario_id: UUID) -> Usuario | None:
        """Busca un usuario por id junto con su perfil, o `None` si no existe."""
        usuario_model = await self._session.get(UsuarioModel, usuario_id)
        if usuario_model is None:
            return None
        return await self._armar_usuario(usuario_model)

    async def incrementar_intentos_login(self, usuario_id: UUID) -> int:
        """Suma un intento fallido de ingreso con un `UPDATE … RETURNING` atómico (`IDE-DI-01`)."""
        resultado = await self._session.execute(
            update(UsuarioModel)
            .where(UsuarioModel.id == usuario_id)
            .values(intentos_fallidos_login=UsuarioModel.intentos_fallidos_login + 1)
            .returning(UsuarioModel.intentos_fallidos_login)
        )
        return resultado.scalar_one()

    async def incrementar_intentos_password(self, usuario_id: UUID) -> int:
        """Suma un intento fallido de cambio de contraseña con un `UPDATE … RETURNING` atómico."""
        resultado = await self._session.execute(
            update(UsuarioModel)
            .where(UsuarioModel.id == usuario_id)
            .values(intentos_fallidos_password=UsuarioModel.intentos_fallidos_password + 1)
            .returning(UsuarioModel.intentos_fallidos_password)
        )
        return resultado.scalar_one()

    async def obtener_por_email(self, email: str) -> Usuario | None:
        """Busca un usuario por email junto con su perfil, o `None` si no existe."""
        resultado = await self._session.execute(
            select(UsuarioModel).where(UsuarioModel.email == email.strip().lower())
        )
        usuario_model = resultado.scalar_one_or_none()
        if usuario_model is None:
            return None
        return await self._armar_usuario(usuario_model)

    async def _armar_usuario(self, usuario_model: UsuarioModel) -> Usuario | None:
        """Resuelve el perfil del modelo y arma la entidad `Usuario`, o `None` si no hay perfil."""
        perfil = await self._resolver_perfil(usuario_model.id)
        if perfil is None:
            return None

        return Usuario(
            id=usuario_model.id,
            nombre=usuario_model.nombre,
            email=usuario_model.email,
            password_hash=usuario_model.password_hash,
            perfil=perfil,
            bloqueada=usuario_model.bloqueada,
            intentos_fallidos_login=usuario_model.intentos_fallidos_login,
            intentos_fallidos_password=usuario_model.intentos_fallidos_password,
            creado_en=usuario_model.creado_en,
            deshabilitada=usuario_model.deshabilitada,
            bloqueada_hasta=usuario_model.bloqueada_hasta,
        )

    async def _resolver_perfil(self, usuario_id: UUID) -> Perfil | None:
        """Busca en qué tabla de perfil está el usuario y arma la entidad correspondiente."""
        for tipo_perfil, model_cls in _MODEL_POR_PERFIL.items():
            perfil_model = await self._session.get(model_cls, usuario_id)
            if perfil_model is None:
                continue
            if isinstance(perfil_model, EstudianteModel):
                return Estudiante(id=usuario_id, comision_id=perfil_model.comision_id)
            return _ENTITY_POR_PERFIL[tipo_perfil](id=usuario_id)
        return None
