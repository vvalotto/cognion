"""Caso de uso: baja de una cuenta — física si no tiene datos asociados, lógica si tiene."""

from __future__ import annotations

from uuid import UUID

from src.identidad.entities.bloqueo_cuenta import es_administrador_operativo
from src.identidad.entities.errors import UltimoAdministradorOperativoError, UsuarioNoExiste
from src.identidad.entities.ports.comision_query_port import ComisionQueryPort
from src.identidad.entities.ports.evaluacion_consulta_port import EvaluacionConsultaPort
from src.identidad.entities.ports.token_recuperacion_password_repository_port import (
    TokenRecuperacionPasswordRepositoryPort,
)
from src.identidad.entities.ports.uso_en_trabajos_port import UsoEnTrabajosPort
from src.identidad.entities.ports.usuario_repository_port import UsuarioRepositoryPort
from src.identidad.entities.usuario import Administrador, Docente, Estudiante, Usuario


class EliminarCuentaUseCase:
    """Da de baja una cuenta: física si no tiene datos asociados, lógica si tiene.

    Docente con Comisiones asignadas, Estudiante con evaluaciones o participaciones en vivo, o
    cualquiera de los dos que figure en un trabajo práctico → deshabilita (`deshabilitada=True`,
    distinto de `bloqueada`). Un Administrador nunca se borra
    físicamente (INV-ID-19) y no se puede deshabilitar al último operativo (INV-ID-20).
    """

    def __init__(
        self,
        usuario_repositorio: UsuarioRepositoryPort,
        comision_query: ComisionQueryPort,
        evaluacion_consulta: EvaluacionConsultaPort,
        token_recuperacion_repositorio: TokenRecuperacionPasswordRepositoryPort,
        uso_en_trabajos: UsoEnTrabajosPort,
    ) -> None:
        """Recibe el repositorio de usuarios y los puertos de consulta a usar."""
        self._usuario_repositorio = usuario_repositorio
        self._comision_query = comision_query
        self._evaluacion_consulta = evaluacion_consulta
        self._token_recuperacion_repositorio = token_recuperacion_repositorio
        self._uso_en_trabajos = uso_en_trabajos

    async def execute(self, usuario_id: UUID) -> Usuario | None:
        """Elimina o deshabilita `usuario_id` según tenga datos asociados.

        Devuelve el `Usuario` deshabilitado si se optó por baja lógica, o `None` si se
        eliminó físicamente. Lanza `UsuarioNoExiste` si la cuenta no existe y
        `UltimoAdministradorOperativoError` si es el único Administrador operativo.
        """
        usuario = await self._usuario_repositorio.obtener_por_id(usuario_id)
        if usuario is None:
            raise UsuarioNoExiste(usuario_id)

        if isinstance(usuario.perfil, Administrador):
            return await self._deshabilitar_administrador(usuario)

        if await self._tiene_datos_asociados(usuario):
            usuario.deshabilitar()
            await self._usuario_repositorio.actualizar(usuario)
            return usuario

        await self._token_recuperacion_repositorio.eliminar_de(usuario_id)
        await self._usuario_repositorio.eliminar(usuario_id)
        return None

    async def _tiene_datos_asociados(self, usuario: Usuario) -> bool:
        """Si algo lo nombra: no se puede borrar sin dejar registros sin dueño."""
        usuario_id, perfil = usuario.id, usuario.perfil
        if await self._uso_en_trabajos.cuenta_figura(usuario_id):
            return True
        if isinstance(perfil, Docente):
            return await self._comision_query.tiene_comisiones_asignadas(usuario_id)
        return isinstance(perfil, Estudiante) and await self._estudiante_tiene_datos(usuario_id)

    async def _estudiante_tiene_datos(self, usuario_id: UUID) -> bool:
        """Evaluaciones iniciadas o participación en una sesión en vivo (`US-RT-05`)."""
        return await self._evaluacion_consulta.tiene_evaluaciones(
            usuario_id
        ) or await self._evaluacion_consulta.tiene_participaciones_en_vivo(usuario_id)

    async def _deshabilitar_administrador(self, usuario: Usuario) -> Usuario:
        """Baja lógica de un Administrador, salvo que sea el único operativo (INV-ID-19/20)."""
        if es_administrador_operativo(usuario):
            otros = await self._usuario_repositorio.contar_administradores_operativos(
                excluyendo=usuario.id
            )
            if otros == 0:
                raise UltimoAdministradorOperativoError(usuario.id)
        usuario.deshabilitar()
        await self._usuario_repositorio.actualizar(usuario)
        return usuario
