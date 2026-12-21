"""Caracterización de las consultas a Identidad desde otros contextos (`US-12.4.2`, `AC-01`).

Fija, antes de mover código, lo que decide quién ve qué: si un docente está en una materia o en una
comisión (con sus casos negativos), si un identificador es de un estudiante, qué comisiones y
estudiantes se listan y cómo se comporta una comisión deshabilitada. Los tres contextos que consultan
(Actividad Evaluativa, Analytics y Banco de Preguntas) deben dar lo mismo.

Requiere una base descartable (`DATABASE_URL` inline).
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any

from src.actividad_evaluativa.frameworks.adapters.comision_consulta_port_in_process import (
    crear_adaptador_de_comisiones as ComisionesDeActividad,
)
from src.actividad_evaluativa.frameworks.adapters.estudiante_consulta_port_in_process import (
    crear_adaptador_de_estudiantes as EstudiantesDeActividad,
)
from src.analytics.frameworks.adapters.comision_consulta_port_in_process import (
    crear_adaptador_de_comisiones as ComisionesDeAnalytics,
)
from src.analytics.frameworks.adapters.estudiante_consulta_port_in_process import (
    crear_adaptador_de_estudiantes as EstudiantesDeAnalytics,
)
from src.banco_preguntas.frameworks.adapters.comision_consulta_port_in_process import (
    crear_adaptador_de_comisiones as ComisionesDeBanco,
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


@dataclass
class _Escenario:
    """Una materia con dos comisiones, un docente en una de ellas y un estudiante."""

    materia: uuid.UUID
    comision: Comision
    otra_comision: Comision
    docente: Usuario
    otro_docente: Usuario
    estudiante: Usuario
    otra_materia: uuid.UUID


async def _usuario(session: Any, email: str, perfil: TipoPerfil, nombre: str) -> Usuario:
    usuario = Usuario.crear(nombre, email, "hash", perfil)
    await SQLAlchemyUsuarioRepository(session).guardar(usuario)
    await session.commit()
    return usuario


async def _escenario(session: Any, sufijo: str) -> _Escenario:
    admin = await _usuario(session, f"adm.{sufijo}@fiuner.edu.ar", TipoPerfil.ADMINISTRADOR, "Adm")
    docente = await _usuario(session, f"doc.{sufijo}@fiuner.edu.ar", TipoPerfil.DOCENTE, "Doc")
    otro = await _usuario(session, f"otro.{sufijo}@fiuner.edu.ar", TipoPerfil.DOCENTE, "Otro")
    materia, otra_materia = uuid.uuid4(), uuid.uuid4()
    comisiones = SQLAlchemyComisionRepository(session)
    comision = Comision.crear(materia, "lu 10-12", admin.id)
    otra_comision = Comision.crear(materia, "ma 14-16", admin.id)
    for c in (comision, otra_comision):
        await comisiones.guardar(c)
    await session.commit()
    comision.asignar_docente(docente.id)
    await comisiones.actualizar(comision)
    await session.commit()
    estudiante = estudiante_en("Ana", f"ana.{sufijo}@fiuner.edu.ar", "hash", comision.id)
    await guardar_usuario(SQLAlchemyUsuarioRepository(session), estudiante)
    await session.commit()
    return _Escenario(materia, comision, otra_comision, docente, otro, estudiante, otra_materia)


async def _deshabilitar(session: Any, comision: Comision) -> None:
    comision.deshabilitar()
    await SQLAlchemyComisionRepository(session).actualizar(comision)
    await session.commit()


class TestAutorizacionDelDocente:
    """Los tres contextos responden igual a la pregunta de si un docente puede operar."""

    async def test_docente_en_la_materia_y_en_la_comision(self, session):
        e = await _escenario(session, "a1")

        for adaptador in (ComisionesDeActividad(session), ComisionesDeAnalytics(session)):
            assert await adaptador.esta_asignado_a_comision(e.docente.id, e.comision.id) is True
            assert await adaptador.esta_asignado_a_materia(e.docente.id, e.materia) is True
        assert await ComisionesDeBanco(session).esta_asignado_a_materia(e.docente.id, e.materia)

    async def test_docente_de_otra_comision_de_la_misma_materia_no_pertenece_a_la_otra(
        self, session
    ):
        e = await _escenario(session, "a2")

        for adaptador in (ComisionesDeActividad(session), ComisionesDeAnalytics(session)):
            assert (
                await adaptador.esta_asignado_a_comision(e.docente.id, e.otra_comision.id) is False
            )

    async def test_docente_sin_asignacion_no_esta_en_la_materia_ni_en_la_comision(self, session):
        e = await _escenario(session, "a3")

        for adaptador in (ComisionesDeActividad(session), ComisionesDeAnalytics(session)):
            assert (
                await adaptador.esta_asignado_a_comision(e.otro_docente.id, e.comision.id) is False
            )
            assert await adaptador.esta_asignado_a_materia(e.otro_docente.id, e.materia) is False
        assert not await ComisionesDeBanco(session).esta_asignado_a_materia(
            e.otro_docente.id, e.materia
        )

    async def test_docente_asignado_no_lo_esta_en_otra_materia(self, session):
        e = await _escenario(session, "a4")

        for adaptador in (ComisionesDeActividad(session), ComisionesDeAnalytics(session)):
            assert await adaptador.esta_asignado_a_materia(e.docente.id, e.otra_materia) is False
        assert not await ComisionesDeBanco(session).esta_asignado_a_materia(
            e.docente.id, e.otra_materia
        )

    async def test_identificadores_inexistentes_no_estan_asignados(self, session):
        e = await _escenario(session, "a5")

        for adaptador in (ComisionesDeActividad(session), ComisionesDeAnalytics(session)):
            assert await adaptador.esta_asignado_a_comision(uuid.uuid4(), e.comision.id) is False
            assert await adaptador.esta_asignado_a_comision(e.docente.id, uuid.uuid4()) is False

    async def test_la_asignacion_sigue_valiendo_con_la_comision_deshabilitada(self, session):
        e = await _escenario(session, "a6")
        await _deshabilitar(session, e.comision)

        assert await ComisionesDeActividad(session).esta_asignado_a_comision(
            e.docente.id, e.comision.id
        )
        assert await ComisionesDeAnalytics(session).esta_asignado_a_materia(e.docente.id, e.materia)


class TestComisionesYEstudiantes:
    async def test_materia_de_una_comision_aun_deshabilitada_o_none_si_no_existe(self, session):
        e = await _escenario(session, "b1")
        adaptador = ComisionesDeActividad(session)

        assert await adaptador.obtener_materia_id(e.comision.id) == e.materia
        await _deshabilitar(session, e.comision)
        assert await adaptador.obtener_materia_id(e.comision.id) == e.materia
        assert await adaptador.obtener_materia_id(uuid.uuid4()) is None

    async def test_analytics_lista_solo_las_comisiones_activas(self, session):
        e = await _escenario(session, "b2")
        adaptador = ComisionesDeAnalytics(session)

        antes = await adaptador.listar_comisiones_por_materia(e.materia)
        assert {(c.id, c.horario) for c in antes} == {
            (e.comision.id, "lu 10-12"),
            (e.otra_comision.id, "ma 14-16"),
        }
        await _deshabilitar(session, e.otra_comision)
        despues = await adaptador.listar_comisiones_por_materia(e.materia)
        assert [c.id for c in despues] == [e.comision.id]
        assert await adaptador.listar_comisiones_por_materia(e.otra_materia) == []

    async def test_analytics_lista_los_estudiantes_de_la_comision(self, session):
        e = await _escenario(session, "b3")
        adaptador = ComisionesDeAnalytics(session)

        assert [(s.id, s.nombre) for s in await adaptador.listar_estudiantes(e.comision.id)] == [
            (e.estudiante.id, "Ana")
        ]
        assert await adaptador.listar_estudiantes(e.otra_comision.id) == []

    async def test_es_estudiante_solo_con_perfil_de_estudiante(self, session):
        e = await _escenario(session, "b4")

        for adaptador in (EstudiantesDeActividad(session), EstudiantesDeAnalytics(session)):
            assert await adaptador.existe(e.estudiante.id) is True
            assert await adaptador.existe(e.docente.id) is False
            assert await adaptador.existe(uuid.uuid4()) is False

    async def test_comision_del_estudiante_es_none_si_es_docente_o_no_existe(self, session):
        e = await _escenario(session, "b5")
        adaptador = EstudiantesDeActividad(session)

        inscripciones = await adaptador.inscripciones(e.estudiante.id)
        assert inscripciones.comisiones_activas() == [e.comision.id]
        assert (await adaptador.inscripciones(e.docente.id)).comisiones_activas() == []
        assert (await adaptador.inscripciones(uuid.uuid4())).comisiones_activas() == []
