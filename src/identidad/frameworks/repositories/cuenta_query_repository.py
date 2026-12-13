"""Gateway SQLAlchemy que implementa `CuentaQueryPort` (RF-03)."""

from __future__ import annotations

from sqlalchemy import ColumnElement, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.identidad.entities.ports.cuenta_query_port import CuentaQueryPort
from src.identidad.entities.resultado_paginado_cuentas import ResultadoPaginadoCuentas
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.db.models import (
    AdministradorModel,
    DocenteModel,
    EstudianteModel,
    UsuarioModel,
)
from src.identidad.frameworks.repositories.usuario_repository import (
    SQLAlchemyUsuarioRepository,
)
from src.shared.entities.tipo_perfil import TipoPerfil

_MODEL_POR_ROL: dict[TipoPerfil, type[AdministradorModel | DocenteModel | EstudianteModel]] = {
    TipoPerfil.ADMINISTRADOR: AdministradorModel,
    TipoPerfil.DOCENTE: DocenteModel,
    TipoPerfil.ESTUDIANTE: EstudianteModel,
}


def _filtros_de_estado(estado: str | None, incluir_inactivas: bool) -> list[ColumnElement[bool]]:
    """Condiciones por estado; sin `incluir_inactivas` se excluyen las deshabilitadas."""
    filtros: list[ColumnElement[bool]] = []
    if not incluir_inactivas:
        filtros.append(UsuarioModel.deshabilitada.is_(False))
    if estado == "activa":
        filtros.append(UsuarioModel.bloqueada.is_(False))
        filtros.append(UsuarioModel.deshabilitada.is_(False))
    elif estado == "bloqueada":
        filtros.append(UsuarioModel.bloqueada.is_(True))
        filtros.append(UsuarioModel.deshabilitada.is_(False))
    elif estado == "inactiva":
        filtros.append(UsuarioModel.deshabilitada.is_(True))
    return filtros


def _filtro_de_busqueda(busqueda: str | None) -> list[ColumnElement[bool]]:
    """Condición por nombre o email (sin distinguir mayúsculas); vacía si no hay búsqueda."""
    if not busqueda:
        return []
    patron = f"%{busqueda}%"
    return [or_(UsuarioModel.nombre.ilike(patron), UsuarioModel.email.ilike(patron))]


class SQLAlchemyCuentaQueryRepository(CuentaQueryPort):
    """Consulta cuentas de usuario filtradas por rol/estado/búsqueda.

    Delega el armado de cada `Usuario` en `SQLAlchemyUsuarioRepository.obtener_por_id()` (API
    pública) en vez de duplicar la resolución de perfil.
    """

    def __init__(self, session: AsyncSession) -> None:
        """Recibe la sesión async a usar y arma el repositorio de usuarios interno."""
        self._session = session
        self._usuario_repo = SQLAlchemyUsuarioRepository(session)

    async def listar(
        self,
        rol: TipoPerfil | None,
        estado: str | None,
        busqueda: str | None,
        pagina: int = 1,
        tamanio_pagina: int = 20,
        incluir_inactivas: bool = False,
    ) -> ResultadoPaginadoCuentas:
        """Lista usuarios filtrados (AND) por rol, estado y búsqueda.

        Devuelve la página pedida, ordenada por `creado_en` (desempate por `id`), junto con
        el `total` de cuentas que matchean los filtros, sin paginar. Sin
        `incluir_inactivas=True`, las cuentas deshabilitadas quedan afuera sin importar
        `estado` (`estado="inactiva"` solo tiene efecto combinado con `incluir_inactivas`).
        """
        filtros = _filtros_de_estado(estado, incluir_inactivas) + _filtro_de_busqueda(busqueda)
        joins: list[type[AdministradorModel | DocenteModel | EstudianteModel]] = []
        if rol is not None:
            joins.append(_MODEL_POR_ROL[rol])

        total_query = select(func.count()).select_from(UsuarioModel)
        for model_cls in joins:
            total_query = total_query.join(model_cls, model_cls.id == UsuarioModel.id)
        total_query = total_query.where(*filtros)
        total = (await self._session.execute(total_query)).scalar_one()

        query = select(UsuarioModel.id)
        for model_cls in joins:
            query = query.join(model_cls, model_cls.id == UsuarioModel.id)
        query = (
            query.where(*filtros)
            .order_by(UsuarioModel.creado_en, UsuarioModel.id)
            .limit(tamanio_pagina)
            .offset((pagina - 1) * tamanio_pagina)
        )

        resultado = await self._session.execute(query)
        usuarios: list[Usuario] = []
        for usuario_id in resultado.scalars().all():
            usuario = await self._usuario_repo.obtener_por_id(usuario_id)
            if usuario is not None:
                usuarios.append(usuario)
        return ResultadoPaginadoCuentas(cuentas=usuarios, total=total)
