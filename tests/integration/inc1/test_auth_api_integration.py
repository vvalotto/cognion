import uuid

import jwt as pyjwt
from httpx import ASGITransport, AsyncClient

from src.app import app
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.repositories.usuario_repository import SQLAlchemyUsuarioRepository
from src.identidad.frameworks.security.password_hasher import BcryptPasswordHasher
from src.settings import settings
from src.shared.entities.tipo_perfil import TipoPerfil
from tests._estudiantes import estudiante_en, guardar_usuario


class TestAuthAPIIntegration:
    async def test_login_exitoso_docente(self, session):
        hasher = BcryptPasswordHasher()
        repo = SQLAlchemyUsuarioRepository(session)
        email = f"docente.{uuid.uuid4()}@fiuner.edu.ar"
        usuario = Usuario.crear("Docente", email, hasher.hash("Docente#2026"), TipoPerfil.DOCENTE)
        await repo.guardar(usuario)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/identidad/login", json={"email": email, "password": "Docente#2026"}
            )

        assert response.status_code == 200
        data = response.json()
        assert data["rol"] == "docente"
        assert data["token_type"] == "bearer"

        payload = pyjwt.decode(
            data["access_token"], settings.secret_key, algorithms=[settings.algorithm]
        )
        assert payload["sub"] == str(usuario.id)
        assert payload["rol"] == "docente"

    async def test_login_exitoso_administrador(self, session):
        hasher = BcryptPasswordHasher()
        repo = SQLAlchemyUsuarioRepository(session)
        email = f"admin.{uuid.uuid4()}@fiuner.edu.ar"
        usuario = Usuario.crear("Admin", email, hasher.hash("Admin#2026"), TipoPerfil.ADMINISTRADOR)
        await repo.guardar(usuario)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/identidad/login", json={"email": email, "password": "Admin#2026"}
            )

        assert response.status_code == 200
        assert response.json()["rol"] == "administrador"

    async def test_login_exitoso_estudiante(self, session):
        from src.identidad.entities.comision import Comision
        from src.identidad.frameworks.repositories.comision_repository import (
            SQLAlchemyComisionRepository,
        )

        hasher = BcryptPasswordHasher()
        usuario_repo = SQLAlchemyUsuarioRepository(session)
        comision_repo = SQLAlchemyComisionRepository(session)
        admin = Usuario.crear(
            "Vic", f"vic.{uuid.uuid4()}@fiuner.edu.ar", hasher.hash("x"), TipoPerfil.ADMINISTRADOR
        )
        await usuario_repo.guardar(admin)
        await session.commit()
        comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
        await comision_repo.guardar(comision)
        await session.commit()

        email = f"estudiante.{uuid.uuid4()}@fiuner.edu.ar"
        estudiante = estudiante_en("Estudiante", email, hasher.hash("Estudiante#2026"), comision.id)
        await guardar_usuario(usuario_repo, estudiante)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/identidad/login", json={"email": email, "password": "Estudiante#2026"}
            )

        assert response.status_code == 200
        assert response.json()["rol"] == "estudiante"

    async def test_login_rechaza_password_incorrecta(self, session):
        hasher = BcryptPasswordHasher()
        repo = SQLAlchemyUsuarioRepository(session)
        email = f"docente.{uuid.uuid4()}@fiuner.edu.ar"
        usuario = Usuario.crear("Docente", email, hasher.hash("Docente#2026"), TipoPerfil.DOCENTE)
        await repo.guardar(usuario)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/identidad/login", json={"email": email, "password": "incorrecta"}
            )

        assert response.status_code == 401

    async def test_login_rechaza_email_inexistente_con_el_mismo_mensaje(self, session):
        hasher = BcryptPasswordHasher()
        repo = SQLAlchemyUsuarioRepository(session)
        email = f"docente.{uuid.uuid4()}@fiuner.edu.ar"
        usuario = Usuario.crear("Docente", email, hasher.hash("Docente#2026"), TipoPerfil.DOCENTE)
        await repo.guardar(usuario)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            respuesta_password_incorrecta = await client.post(
                "/identidad/login", json={"email": email, "password": "incorrecta"}
            )
            respuesta_email_inexistente = await client.post(
                "/identidad/login",
                json={"email": "no-existe@fiuner.edu.ar", "password": "cualquiera"},
            )

        assert respuesta_password_incorrecta.status_code == 401
        assert respuesta_email_inexistente.status_code == 401
        assert (
            respuesta_password_incorrecta.json()["detail"]
            == respuesta_email_inexistente.json()["detail"]
        )


class TestBloqueoCuentaLoginAPIIntegration:
    """US-2.2.1: bloqueo automático de cuenta por 3 intentos fallidos consecutivos."""

    async def test_tercer_fallo_consecutivo_bloquea_la_cuenta(self, session):
        hasher = BcryptPasswordHasher()
        repo = SQLAlchemyUsuarioRepository(session)
        email = f"docente.{uuid.uuid4()}@fiuner.edu.ar"
        usuario = Usuario.crear("Docente", email, hasher.hash("Docente#2026"), TipoPerfil.DOCENTE)
        await repo.guardar(usuario)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            for _ in range(3):
                response = await client.post(
                    "/identidad/login", json={"email": email, "password": "incorrecta"}
                )
                assert response.status_code == 401

        actualizado = await repo.obtener_por_id(usuario.id)
        assert actualizado is not None
        assert actualizado.bloqueada is True
        assert actualizado.intentos_fallidos_login == 3

    async def test_intento_sobre_cuenta_ya_bloqueada_responde_403(self, session):
        hasher = BcryptPasswordHasher()
        repo = SQLAlchemyUsuarioRepository(session)
        email = f"docente.{uuid.uuid4()}@fiuner.edu.ar"
        usuario = Usuario.crear("Docente", email, hasher.hash("Docente#2026"), TipoPerfil.DOCENTE)
        await repo.guardar(usuario)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            for _ in range(3):
                await client.post(
                    "/identidad/login", json={"email": email, "password": "incorrecta"}
                )

            response = await client.post(
                "/identidad/login", json={"email": email, "password": "Docente#2026"}
            )

        assert response.status_code == 403

    async def test_acierto_antes_del_limite_resetea_el_contador(self, session):
        hasher = BcryptPasswordHasher()
        repo = SQLAlchemyUsuarioRepository(session)
        email = f"docente.{uuid.uuid4()}@fiuner.edu.ar"
        usuario = Usuario.crear("Docente", email, hasher.hash("Docente#2026"), TipoPerfil.DOCENTE)
        await repo.guardar(usuario)
        await session.commit()

        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            await client.post("/identidad/login", json={"email": email, "password": "incorrecta"})
            await client.post("/identidad/login", json={"email": email, "password": "incorrecta"})
            response = await client.post(
                "/identidad/login", json={"email": email, "password": "Docente#2026"}
            )

        assert response.status_code == 200
        actualizado = await repo.obtener_por_id(usuario.id)
        assert actualizado is not None
        assert actualizado.intentos_fallidos_login == 0
        assert actualizado.bloqueada is False
