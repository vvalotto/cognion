"""Tests de integración de `SQLAlchemyComisionQueryRepository` contra PostgreSQL (US-4.2.2)."""

import uuid

from src.identidad.entities.comision import Comision
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.repositories.comision_query_repository import (
    SQLAlchemyComisionQueryRepository,
)
from src.identidad.frameworks.repositories.comision_repository import (
    SQLAlchemyComisionRepository,
)
from src.identidad.frameworks.repositories.usuario_repository import SQLAlchemyUsuarioRepository
from src.shared.entities.tipo_perfil import TipoPerfil
from tests._estudiantes import estudiante_en, guardar_usuario


class TestListarComisionesPorMateria:
    async def test_materia_con_comisiones(self, session):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        query_repo = SQLAlchemyComisionQueryRepository(session)
        admin = Usuario.crear("Vic", "vic.query1@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR)
        await usuario_repo.guardar(admin)
        await session.commit()
        materia_id = uuid.uuid4()
        comision_1 = Comision.crear(materia_id, "lu 10-12", admin.id)
        comision_2 = Comision.crear(materia_id, "ma 14-16", admin.id)
        await comision_repo.guardar(comision_1)
        await comision_repo.guardar(comision_2)
        await session.commit()

        resultado = await query_repo.listar_comisiones_por_materia(materia_id)

        assert {c.id for c in resultado} == {comision_1.id, comision_2.id}

    async def test_comision_sin_docente_devuelve_docentes_asignados_vacio(self, session):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        query_repo = SQLAlchemyComisionQueryRepository(session)
        admin = Usuario.crear("Vic", "vic.query4@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR)
        await usuario_repo.guardar(admin)
        await session.commit()
        materia_id = uuid.uuid4()
        comision = Comision.crear(materia_id, "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()

        resultado = await query_repo.listar_comisiones_por_materia(materia_id)

        assert resultado[0].docentes_asignados == []

    async def test_comision_con_docente_asignado_devuelve_su_id(self, session):
        """`US-ADJ-23`: el gateway ya no hardcodea `docentes_asignados=[]`."""
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        query_repo = SQLAlchemyComisionQueryRepository(session)
        admin = Usuario.crear("Vic", "vic.query5@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR)
        docente = Usuario.crear("Doc", "doc.query5@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        await usuario_repo.guardar(admin)
        await usuario_repo.guardar(docente)
        await session.commit()
        materia_id = uuid.uuid4()
        comision = Comision.crear(materia_id, "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()
        comision.asignar_docente(docente.id)
        await comision_repo.actualizar(comision)
        await session.commit()

        resultado = await query_repo.listar_comisiones_por_materia(materia_id)

        assert resultado[0].docentes_asignados == [docente.id]

    async def test_materia_sin_comisiones_devuelve_lista_vacia(self, session):
        query_repo = SQLAlchemyComisionQueryRepository(session)

        resultado = await query_repo.listar_comisiones_por_materia(uuid.uuid4())

        assert resultado == []


class TestListarEstudiantes:
    async def test_comision_con_estudiantes(self, session):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        query_repo = SQLAlchemyComisionQueryRepository(session)
        admin = Usuario.crear("Vic", "vic.query2@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR)
        await usuario_repo.guardar(admin)
        await session.commit()
        comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()
        estudiante = estudiante_en("Ana Pérez", "ana.query@fiuner.edu.ar", "hash", comision.id)
        await guardar_usuario(usuario_repo, estudiante)
        await session.commit()

        resultado = await query_repo.listar_estudiantes(comision.id)

        assert len(resultado) == 1
        assert resultado[0].id == estudiante.id
        assert resultado[0].nombre == "Ana Pérez"

    async def test_comision_sin_estudiantes_devuelve_lista_vacia(self, session):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        query_repo = SQLAlchemyComisionQueryRepository(session)
        admin = Usuario.crear("Vic", "vic.query3@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR)
        await usuario_repo.guardar(admin)
        await session.commit()
        comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()

        resultado = await query_repo.listar_estudiantes(comision.id)

        assert resultado == []


class TestTieneComisionesAsignadas:
    async def test_docente_con_comision_asignada_devuelve_true(self, session):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        query_repo = SQLAlchemyComisionQueryRepository(session)
        admin = Usuario.crear("Vic", "vic.query6@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR)
        docente = Usuario.crear("Doc", "doc.query6@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        await usuario_repo.guardar(admin)
        await usuario_repo.guardar(docente)
        await session.commit()
        comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()
        comision.asignar_docente(docente.id)
        await comision_repo.actualizar(comision)
        await session.commit()

        resultado = await query_repo.tiene_comisiones_asignadas(docente.id)

        assert resultado is True

    async def test_docente_sin_comision_asignada_devuelve_false(self, session):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        query_repo = SQLAlchemyComisionQueryRepository(session)
        docente = Usuario.crear("Doc", "doc.query7@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        await usuario_repo.guardar(docente)
        await session.commit()

        resultado = await query_repo.tiene_comisiones_asignadas(docente.id)

        assert resultado is False


class TestDocentePerteneceAComision:
    """`US-ADJ-57`: primitiva de pertenencia a una comisión puntual."""

    async def test_docente_asignado_devuelve_true(self, session):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        query_repo = SQLAlchemyComisionQueryRepository(session)
        admin = Usuario.crear(
            "Vic", "vic.pertenece1@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        docente = Usuario.crear("Doc", "doc.pertenece1@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        await usuario_repo.guardar(admin)
        await usuario_repo.guardar(docente)
        await session.commit()
        comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()
        comision.asignar_docente(docente.id)
        await comision_repo.actualizar(comision)
        await session.commit()

        resultado = await query_repo.docente_pertenece_a_comision(docente.id, comision.id)

        assert resultado is True

    async def test_docente_no_asignado_devuelve_false(self, session):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        query_repo = SQLAlchemyComisionQueryRepository(session)
        admin = Usuario.crear(
            "Vic", "vic.pertenece2@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        docente = Usuario.crear("Doc", "doc.pertenece2@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        await usuario_repo.guardar(admin)
        await usuario_repo.guardar(docente)
        await session.commit()
        comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()

        resultado = await query_repo.docente_pertenece_a_comision(docente.id, comision.id)

        assert resultado is False

    async def test_docente_asignado_a_otra_comision_devuelve_false(self, session):
        """No alcanza con estar asignado a ALGUNA comisión — tiene que ser esta puntual."""
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        query_repo = SQLAlchemyComisionQueryRepository(session)
        admin = Usuario.crear(
            "Vic", "vic.pertenece3@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        docente = Usuario.crear("Doc", "doc.pertenece3@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        await usuario_repo.guardar(admin)
        await usuario_repo.guardar(docente)
        await session.commit()
        comision_propia = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
        comision_ajena = Comision.crear(uuid.uuid4(), "ma 14-16", admin.id)
        await comision_repo.guardar(comision_propia)
        await comision_repo.guardar(comision_ajena)
        await session.commit()
        comision_propia.asignar_docente(docente.id)
        await comision_repo.actualizar(comision_propia)
        await session.commit()

        resultado = await query_repo.docente_pertenece_a_comision(docente.id, comision_ajena.id)

        assert resultado is False


class TestDocenteTieneComisionEnMateria:
    """`US-ADJ-57`: primitiva de pertenencia a nivel materia (cualquiera de sus comisiones)."""

    async def test_docente_con_una_comision_en_la_materia_devuelve_true(self, session):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        query_repo = SQLAlchemyComisionQueryRepository(session)
        admin = Usuario.crear("Vic", "vic.materia1@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR)
        docente = Usuario.crear("Doc", "doc.materia1@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        await usuario_repo.guardar(admin)
        await usuario_repo.guardar(docente)
        await session.commit()
        materia_id = uuid.uuid4()
        comision = Comision.crear(materia_id, "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()
        comision.asignar_docente(docente.id)
        await comision_repo.actualizar(comision)
        await session.commit()

        resultado = await query_repo.docente_tiene_comision_en_materia(docente.id, materia_id)

        assert resultado is True

    async def test_docente_sin_comisiones_en_la_materia_devuelve_false(self, session):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        query_repo = SQLAlchemyComisionQueryRepository(session)
        docente = Usuario.crear("Doc", "doc.materia2@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        await usuario_repo.guardar(docente)
        await session.commit()

        resultado = await query_repo.docente_tiene_comision_en_materia(docente.id, uuid.uuid4())

        assert resultado is False

    async def test_docente_asignado_en_otra_materia_devuelve_false(self, session):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        query_repo = SQLAlchemyComisionQueryRepository(session)
        admin = Usuario.crear("Vic", "vic.materia3@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR)
        docente = Usuario.crear("Doc", "doc.materia3@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE)
        await usuario_repo.guardar(admin)
        await usuario_repo.guardar(docente)
        await session.commit()
        comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()
        comision.asignar_docente(docente.id)
        await comision_repo.actualizar(comision)
        await session.commit()

        resultado = await query_repo.docente_tiene_comision_en_materia(docente.id, uuid.uuid4())

        assert resultado is False


class TestExisteComisionEnMateria:
    """`US-9.4.1`: reemplaza la lectura directa de `ComisionModel` desde Banco de Preguntas."""

    async def test_materia_sin_comisiones(self, session):
        query_repo = SQLAlchemyComisionQueryRepository(session)

        assert await query_repo.existe_comision_en_materia(uuid.uuid4()) is False

    async def test_materia_con_comision_activa(self, session):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        admin = Usuario.crear("Vic", "vic.query9@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR)
        await usuario_repo.guardar(admin)
        await session.commit()
        materia_id = uuid.uuid4()
        await SQLAlchemyComisionRepository(session).guardar(
            Comision.crear(materia_id, "lu 10-12", admin.id)
        )
        await session.commit()

        assert await SQLAlchemyComisionQueryRepository(session).existe_comision_en_materia(
            materia_id
        )

    async def test_materia_solo_con_comision_deshabilitada(self, session):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        admin = Usuario.crear("Vic", "vic.query10@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR)
        await usuario_repo.guardar(admin)
        await session.commit()
        materia_id = uuid.uuid4()
        comision = Comision.crear(materia_id, "lu 10-12", admin.id)
        comision_repo = SQLAlchemyComisionRepository(session)
        await comision_repo.guardar(comision)
        await session.commit()
        comision.deshabilitar()
        await comision_repo.actualizar(comision)
        await session.commit()

        assert await SQLAlchemyComisionQueryRepository(session).existe_comision_en_materia(
            materia_id
        )
