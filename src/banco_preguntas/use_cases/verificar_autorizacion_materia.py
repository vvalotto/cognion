"""Servicio compartido de autorización por materia (`US-ADJ-57`, `US-RT-10`)."""

from __future__ import annotations

from uuid import UUID

from src.banco_preguntas.entities.banco import Banco
from src.banco_preguntas.entities.errors import (
    BancoNoExiste,
    MateriaDeshabilitada,
    MateriaNoAutorizada,
)
from src.banco_preguntas.entities.ports.banco_repository_port import BancoRepositoryPort
from src.banco_preguntas.entities.ports.comision_consulta_port import ComisionConsultaPort
from src.banco_preguntas.entities.ports.materia_repository_port import MateriaRepositoryPort


class VerificarAutorizacionMateriaService:
    """Único lugar donde Banco comprueba que el docente puede operar sobre el banco de una materia.

    La autorización del Docente por materia es una responsabilidad propia, compartida por los
    casos de uso de preguntas (`US-ADJ-57`): se resuelve en un solo lugar y `docente_id` es
    obligatorio, así que un docente sin identificador se rechaza (`US-RT-10`, `BAN-PR-04`).
    """

    def __init__(
        self,
        banco_repositorio: BancoRepositoryPort,
        comision_consulta: ComisionConsultaPort,
        materia_repositorio: MateriaRepositoryPort,
    ) -> None:
        """Recibe los repositorios de bancos y de materias y el puerto de consulta de Comisión."""
        self._banco_repositorio = banco_repositorio
        self._comision_consulta = comision_consulta
        self._materia_repositorio = materia_repositorio

    async def verificar(self, banco_id: UUID, docente_id: UUID) -> Banco:
        """Devuelve el banco si el docente tiene alguna Comisión asignada en su materia.

        Levanta `BancoNoExiste` si el banco no existe y `MateriaNoAutorizada` si el Docente no
        tiene ninguna Comisión asignada en su materia.
        """
        banco = await self._banco_repositorio.obtener_por_id(banco_id)
        if banco is None:
            raise BancoNoExiste(banco_id)
        if not await self._comision_consulta.esta_asignado_a_materia(docente_id, banco.materia_id):
            raise MateriaNoAutorizada(banco.materia_id)
        return banco

    async def verificar_para_cargar(self, banco_id: UUID, docente_id: UUID) -> Banco:
        """Lo mismo que `verificar` y además exige que la materia siga activa (`BAN-PR-03`).

        Una materia dada de baja se consulta pero no admite cargar preguntas:
        `MateriaDeshabilitada`.
        """
        banco = await self.verificar(banco_id, docente_id)
        materia = await self._materia_repositorio.obtener_por_id(banco.materia_id)
        if materia is not None and not materia.activa:
            raise MateriaDeshabilitada(banco.materia_id)
        return banco
