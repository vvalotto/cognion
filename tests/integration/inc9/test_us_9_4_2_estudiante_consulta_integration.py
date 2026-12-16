"""Caracterización de `EstudianteConsultaPortInProcess` de Actividad Evaluativa (US-9.4.2, ADR-026).

Fija el comportamiento del adaptador contra PostgreSQL real; debe dar lo mismo antes y después de que
deje de leer `UsuarioModel` de Identidad. Requiere base descartable (`DATABASE_URL` inline).
"""

from __future__ import annotations

import uuid

from sqlalchemy import event

from src.actividad_evaluativa.frameworks.adapters.estudiante_consulta_port_in_process import (
    crear_adaptador_de_estudiantes,
)
from src.identidad.entities.comision import Comision
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.repositories.comision_repository import (
    SQLAlchemyComisionRepository,
)
from src.identidad.frameworks.repositories.usuario_repository import (
    SQLAlchemyUsuarioRepository,
)
from src.shared.entities.tipo_perfil import TipoPerfil
from tests._estudiantes import estudiante_en, guardar_usuario


async def _estudiante(session, nombre: str, email: str) -> tuple[Usuario, Comision]:
    usuarios = SQLAlchemyUsuarioRepository(session)
    admin = Usuario.crear("Vic", f"adm.{email}", "hash", TipoPerfil.ADMINISTRADOR)
    await usuarios.guardar(admin)
    await session.commit()
    comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
    await SQLAlchemyComisionRepository(session).guardar(comision)
    await session.commit()
    estudiante = estudiante_en(nombre, email, "hash", comision.id)
    await guardar_usuario(usuarios, estudiante)
    await session.commit()
    return estudiante, comision


class TestObtenerNombres:
    async def test_lista_vacia(self, session):
        assert await crear_adaptador_de_estudiantes(session).obtener_nombres([]) == {}

    async def test_ids_existentes(self, session):
        ana, _ = await _estudiante(session, "Ana", "ana.942a@fiuner.edu.ar")
        beto, _ = await _estudiante(session, "Beto", "beto.942a@fiuner.edu.ar")

        resultado = await crear_adaptador_de_estudiantes(session).obtener_nombres([ana.id, beto.id])

        assert resultado == {ana.id: "Ana", beto.id: "Beto"}

    async def test_id_inexistente_no_aparece(self, session):
        ana, _ = await _estudiante(session, "Ana", "ana.942b@fiuner.edu.ar")
        fantasma = uuid.uuid4()

        resultado = await crear_adaptador_de_estudiantes(session).obtener_nombres(
            [ana.id, fantasma]
        )

        assert resultado == {ana.id: "Ana"}

    async def test_una_sola_sentencia_por_lote(self, session):
        ana, _ = await _estudiante(session, "Ana", "ana.942c@fiuner.edu.ar")
        beto, _ = await _estudiante(session, "Beto", "beto.942c@fiuner.edu.ar")
        adaptador = crear_adaptador_de_estudiantes(session)
        sentencias: list[str] = []

        def contar(conn, cursor, statement, parameters, context, executemany):
            sentencias.append(statement)

        motor = session.bind.sync_engine
        event.listen(motor, "before_cursor_execute", contar)
        try:
            await adaptador.obtener_nombres([ana.id, beto.id, uuid.uuid4()])
        finally:
            event.remove(motor, "before_cursor_execute", contar)

        assert len(sentencias) == 1


class TestExisteYComision:
    async def test_existe_y_comision_id(self, session):
        ana, comision = await _estudiante(session, "Ana", "ana.942d@fiuner.edu.ar")
        adaptador = crear_adaptador_de_estudiantes(session)

        assert await adaptador.existe(ana.id) is True
        assert await adaptador.existe(uuid.uuid4()) is False
        assert (await adaptador.inscripciones(ana.id)).comisiones_activas() == [comision.id]
        assert (await adaptador.inscripciones(uuid.uuid4())).comisiones_activas() == []
