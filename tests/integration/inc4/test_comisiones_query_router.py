"""Tests de integración HTTP de los endpoints de consulta de comisiones (US-4.2.2).

Cubre los escenarios de `tests/features/inc4/US-4.2.2-comision-query-port.feature`.
"""

import uuid

from httpx import ASGITransport, AsyncClient

from src.app import app
from src.identidad.entities.comision import Comision
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.repositories.comision_repository import (
    SQLAlchemyComisionRepository,
)
from src.identidad.frameworks.repositories.usuario_repository import SQLAlchemyUsuarioRepository
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.security.jwt_pyjwt import PyJWTIssuer
from tests._estudiantes import estudiante_en, guardar_usuario


def _headers_estudiante() -> dict[str, str]:
    jwt_vo = PyJWTIssuer().emitir(uuid.uuid4(), TipoPerfil.ESTUDIANTE)
    return {"Authorization": f"Bearer {jwt_vo.token}"}


def _headers_docente(docente_id) -> dict[str, str]:
    """JWT de un Docente puntual (`US-ADJ-57`) — `docente_headers` no está asignado a nada."""
    jwt_vo = PyJWTIssuer().emitir(docente_id, TipoPerfil.DOCENTE)
    return {"Authorization": f"Bearer {jwt_vo.token}"}


async def _crear_materia(client, admin_headers, nombre: str) -> str:
    response = await client.post("/materias", json={"nombre": nombre}, headers=admin_headers)
    return response.json()["id"]


class TestListarComisionesPorMateria:
    async def test_materia_con_comisiones(self, session, admin_headers):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        admin = Usuario.crear(
            "Vic", f"vic.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        docente = Usuario.crear(
            "Doc", f"doc.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE
        )
        await usuario_repo.guardar(admin)
        await usuario_repo.guardar(docente)
        await session.commit()
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            materia_id = await _crear_materia(client, admin_headers, f"IS {uuid.uuid4()}")
            comision_repo = SQLAlchemyComisionRepository(session)
            comision_1 = Comision.crear(uuid.UUID(materia_id), "lu 10-12", admin.id)
            comision_2 = Comision.crear(uuid.UUID(materia_id), "ma 14-16", admin.id)
            await comision_repo.guardar(comision_1)
            await comision_repo.guardar(comision_2)
            await session.commit()
            comision_1.asignar_docente(docente.id)
            comision_2.asignar_docente(docente.id)
            await comision_repo.actualizar(comision_1)
            await comision_repo.actualizar(comision_2)
            await session.commit()

            response = await client.get(
                f"/materias/{materia_id}/comisiones", headers=_headers_docente(docente.id)
            )

        assert response.status_code == 200
        ids = {c["id"] for c in response.json()}
        assert ids == {str(comision_1.id), str(comision_2.id)}

    async def test_docente_sin_ninguna_comision_asignada_devuelve_403(self, session, admin_headers):
        """`US-ADJ-57`: el Docente sin comisiones en la materia no puede listarlas."""
        admin = Usuario.crear(
            "Vic", f"vic.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        docente = Usuario.crear(
            "Doc", f"doc.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE
        )
        await SQLAlchemyUsuarioRepository(session).guardar(admin)
        await SQLAlchemyUsuarioRepository(session).guardar(docente)
        await session.commit()
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            materia_id = await _crear_materia(client, admin_headers, f"IS {uuid.uuid4()}")
            comision = Comision.crear(uuid.UUID(materia_id), "lu 10-12", admin.id)
            await SQLAlchemyComisionRepository(session).guardar(comision)
            await session.commit()

            response = await client.get(
                f"/materias/{materia_id}/comisiones", headers=_headers_docente(docente.id)
            )

        assert response.status_code == 403

    async def test_docente_ve_solo_su_comision(self, session, admin_headers):
        """`US-ADJ-57`: con comisiones ajenas en la misma materia, ve solo la propia."""
        admin = Usuario.crear(
            "Vic", f"vic.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        docente = Usuario.crear(
            "Doc", f"doc.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE
        )
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        await usuario_repo.guardar(admin)
        await usuario_repo.guardar(docente)
        await session.commit()
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            materia_id = await _crear_materia(client, admin_headers, f"IS {uuid.uuid4()}")
            comision_repo = SQLAlchemyComisionRepository(session)
            propia = Comision.crear(uuid.UUID(materia_id), "lu 10-12", admin.id)
            ajena = Comision.crear(uuid.UUID(materia_id), "ma 14-16", admin.id)
            await comision_repo.guardar(propia)
            await comision_repo.guardar(ajena)
            await session.commit()
            propia.asignar_docente(docente.id)
            await comision_repo.actualizar(propia)
            await session.commit()

            response = await client.get(
                f"/materias/{materia_id}/comisiones", headers=_headers_docente(docente.id)
            )

        assert response.status_code == 200
        assert [c["id"] for c in response.json()] == [str(propia.id)]

    async def test_materia_inexistente_devuelve_404(self, docente_headers):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/materias/{uuid.uuid4()}/comisiones", headers=docente_headers
            )

        assert response.status_code == 404

    async def test_rol_distinto_de_docente_devuelve_403(self, docente_headers, admin_headers):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            materia_id = await _crear_materia(client, admin_headers, f"IS {uuid.uuid4()}")

            response = await client.get(
                f"/materias/{materia_id}/comisiones", headers=_headers_estudiante()
            )

        assert response.status_code == 403

    async def test_administrador_tiene_acceso(self, docente_headers, admin_headers):
        """`US-ADJ-23`: el Administrador necesita este endpoint para la pantalla de Comisiones."""
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            materia_id = await _crear_materia(client, admin_headers, f"IS {uuid.uuid4()}")

            response = await client.get(f"/materias/{materia_id}/comisiones", headers=admin_headers)

        assert response.status_code == 200

    async def test_respuesta_incluye_docentes_asignados(
        self, session, docente_headers, admin_headers
    ):
        """`US-ADJ-23`: `ComisionResumenResponse` expone `docentes_asignados`."""
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        admin = Usuario.crear(
            "Vic", f"vic.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        docente = Usuario.crear(
            "Doc", f"doc.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE
        )
        await usuario_repo.guardar(admin)
        await usuario_repo.guardar(docente)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            materia_id = await _crear_materia(client, admin_headers, f"IS {uuid.uuid4()}")
            comision = Comision.crear(uuid.UUID(materia_id), "lu 10-12", admin.id)
            await comision_repo.guardar(comision)
            await session.commit()
            comision.asignar_docente(docente.id)
            await comision_repo.actualizar(comision)
            await session.commit()

            response = await client.get(f"/materias/{materia_id}/comisiones", headers=admin_headers)

        assert response.status_code == 200
        assert response.json()[0]["docentes_asignados"] == [str(docente.id)]


class TestListarEstudiantes:
    async def test_comision_con_estudiantes(self, session, admin_headers):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        admin = Usuario.crear(
            "Vic", f"vic.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        docente = Usuario.crear(
            "Doc", f"doc.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE
        )
        await usuario_repo.guardar(admin)
        await usuario_repo.guardar(docente)
        await session.commit()
        comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()
        comision.asignar_docente(docente.id)
        await comision_repo.actualizar(comision)
        await session.commit()
        estudiante = estudiante_en(
            "Ana Pérez", f"ana.{uuid.uuid4()}@fiuner.edu.ar", "hash", comision.id
        )
        await guardar_usuario(usuario_repo, estudiante)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/comisiones/{comision.id}/estudiantes", headers=_headers_docente(docente.id)
            )

        assert response.status_code == 200
        assert response.json() == [{"id": str(estudiante.id), "nombre": "Ana Pérez"}]

    async def test_docente_no_asignado_devuelve_403(self, session, admin_headers):
        """`US-ADJ-57`: el Docente que llama debe estar asignado a esta comisión puntual."""
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        admin = Usuario.crear(
            "Vic", f"vic.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        docente = Usuario.crear(
            "Doc", f"doc.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE
        )
        await usuario_repo.guardar(admin)
        await usuario_repo.guardar(docente)
        await session.commit()
        comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/comisiones/{comision.id}/estudiantes", headers=_headers_docente(docente.id)
            )

        assert response.status_code == 403

    async def test_comision_sin_estudiantes_devuelve_lista_vacia(self, session, admin_headers):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        admin = Usuario.crear(
            "Vic", f"vic.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        docente = Usuario.crear(
            "Doc", f"doc.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE
        )
        await usuario_repo.guardar(admin)
        await usuario_repo.guardar(docente)
        await session.commit()
        comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()
        comision.asignar_docente(docente.id)
        await comision_repo.actualizar(comision)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/comisiones/{comision.id}/estudiantes", headers=_headers_docente(docente.id)
            )

        assert response.status_code == 200
        assert response.json() == []

    async def test_comision_inexistente_devuelve_404(self, docente_headers):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/comisiones/{uuid.uuid4()}/estudiantes", headers=docente_headers
            )

        assert response.status_code == 404

    async def test_administrador_tiene_acceso(self, session, admin_headers):
        """`US-ADJ-23`: el Administrador necesita este endpoint para la pantalla de Comisiones."""
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        admin = Usuario.crear(
            "Vic", f"vic.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        await usuario_repo.guardar(admin)
        await session.commit()
        comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/comisiones/{comision.id}/estudiantes", headers=admin_headers
            )

        assert response.status_code == 200

    async def test_estudiante_no_tiene_acceso(self, session):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        admin = Usuario.crear(
            "Vic", f"vic.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        await usuario_repo.guardar(admin)
        await session.commit()
        comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/comisiones/{comision.id}/estudiantes", headers=_headers_estudiante()
            )

        assert response.status_code == 403


class TestObtenerComision:
    """`US-ADJ-25`: detalle de una comisión puntual, sin conocer su `materia_id`."""

    async def test_comision_sin_docente_asignado(self, session, admin_headers):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        admin = Usuario.crear(
            "Vic", f"vic.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        await usuario_repo.guardar(admin)
        await session.commit()
        comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(f"/comisiones/{comision.id}", headers=admin_headers)

        assert response.status_code == 200
        assert response.json()["docentes_asignados"] == []

    async def test_comision_con_docente_asignado(self, session, admin_headers):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        admin = Usuario.crear(
            "Vic", f"vic.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        docente = Usuario.crear(
            "Doc", f"doc.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE
        )
        await usuario_repo.guardar(admin)
        await usuario_repo.guardar(docente)
        await session.commit()
        comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()
        comision.asignar_docente(docente.id)
        await comision_repo.actualizar(comision)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(f"/comisiones/{comision.id}", headers=admin_headers)

        assert response.status_code == 200
        assert response.json()["docentes_asignados"] == [str(docente.id)]

    async def test_comision_inexistente_devuelve_404(self, admin_headers):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(f"/comisiones/{uuid.uuid4()}", headers=admin_headers)

        assert response.status_code == 404

    async def test_docente_asignado_tiene_acceso(self, session, admin_headers):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        admin = Usuario.crear(
            "Vic", f"vic.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        docente = Usuario.crear(
            "Doc", f"doc.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE
        )
        await usuario_repo.guardar(admin)
        await usuario_repo.guardar(docente)
        await session.commit()
        comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()
        comision.asignar_docente(docente.id)
        await comision_repo.actualizar(comision)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/comisiones/{comision.id}", headers=_headers_docente(docente.id)
            )

        assert response.status_code == 200

    async def test_docente_no_asignado_devuelve_403(self, session, admin_headers):
        """`US-ADJ-57`: el Docente que llama debe estar asignado a esta comisión puntual."""
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        admin = Usuario.crear(
            "Vic", f"vic.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        docente = Usuario.crear(
            "Doc", f"doc.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.DOCENTE
        )
        await usuario_repo.guardar(admin)
        await usuario_repo.guardar(docente)
        await session.commit()
        comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(
                f"/comisiones/{comision.id}", headers=_headers_docente(docente.id)
            )

        assert response.status_code == 403

    async def test_estudiante_no_tiene_acceso(self, session, admin_headers):
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        admin = Usuario.crear(
            "Vic", f"vic.{uuid.uuid4()}@fiuner.edu.ar", "hash", TipoPerfil.ADMINISTRADOR
        )
        await usuario_repo.guardar(admin)
        await session.commit()
        comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.get(f"/comisiones/{comision.id}", headers=_headers_estudiante())

        assert response.status_code == 403
