"""Tests HTTP de `POST /sesiones-en-vivo` (US-6.1.2).

Cubre uno a uno los escenarios de `tests/features/inc6/US-6.1.2-crear-sesion-en-vivo.feature`,
contra la app real y la base de datos local (mismo criterio que `tests/integration/inc3`).
"""

from __future__ import annotations

import uuid

from httpx import ASGITransport, AsyncClient
from sqlalchemy import text

from src.app import app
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
from src.shared.frameworks.security.jwt_pyjwt import PyJWTIssuer


def _headers(usuario_id: uuid.UUID, rol: TipoPerfil) -> dict[str, str]:
    return {"Authorization": f"Bearer {PyJWTIssuer().emitir(usuario_id, rol).token}"}


async def _crear_materia_con_preguntas_y_comision(
    client: AsyncClient,
    session,
    admin_headers: dict,
    cantidad: int,
    unidad: str = "Unidad 1",
    tema: str = "Tema",
) -> tuple[str, str, dict[str, str]]:
    """Crea materia, Comisión con Docente real asignado, y carga `cantidad` preguntas.

    `US-ADJ-57`: `POST /preguntas/verdadero-falso` y `POST /sesiones-en-vivo` exigen que el
    Docente que llama tenga una Comisión asignada en la materia/Comisión — se crea y asigna
    antes de cargar, no con la fixture `docente_headers` (JWT anónimo sin fila `Usuario`, no
    asignable). Devuelve `(materia_id, comision_id, headers_del_docente_asignado)`.
    """
    creada = await client.post(
        "/materias", json={"nombre": f"Materia {uuid.uuid4()}"}, headers=admin_headers
    )
    banco_id = creada.json()["banco_id"]
    materia_id = creada.json()["id"]

    hasher = BcryptPasswordHasher()
    admin = Usuario.crear(
        "Admin", f"admin.{uuid.uuid4()}@fiuner.edu.ar", hasher.hash("x"), TipoPerfil.ADMINISTRADOR
    )
    await SQLAlchemyUsuarioRepository(session).guardar(admin)
    await session.commit()
    docente_usuario = Usuario.crear(
        "Docente", f"docente.{uuid.uuid4()}@fiuner.edu.ar", hasher.hash("x"), TipoPerfil.DOCENTE
    )
    await SQLAlchemyUsuarioRepository(session).guardar(docente_usuario)
    await session.commit()

    comision_repo = SQLAlchemyComisionRepository(session)
    comision = Comision.crear(uuid.UUID(materia_id), "lu 10-12", admin.id)
    await comision_repo.guardar(comision)
    await session.commit()
    comision.asignar_docente(docente_usuario.id)
    await comision_repo.actualizar(comision)
    await session.commit()

    docente_headers_reales = _headers(docente_usuario.id, TipoPerfil.DOCENTE)
    for i in range(cantidad):
        await client.post(
            "/preguntas/verdadero-falso",
            json={
                "banco_id": banco_id,
                "texto": f"Pregunta {i}",
                "respuesta_correcta": True,
                "unidad_tematica": unidad,
                "tema": tema,
                "dificultad": "medio",
                "importancia": "alto",
            },
            headers=docente_headers_reales,
        )
    return materia_id, str(comision.id), docente_headers_reales


async def _contar_streams_de_sesiones(session) -> int:
    resultado = await session.execute(
        text("SELECT count(DISTINCT aggregate_id) FROM events WHERE aggregate_type = :t"),
        {"t": "ActividadEvaluativaEnVivo"},
    )
    return resultado.scalar_one()


class TestCrearSesionEnVivoAPIIntegration:
    async def test_creacion_exitosa(self, session, admin_headers):
        antes = await _contar_streams_de_sesiones(session)
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            (
                materia_id,
                comision_id,
                docente_headers,
            ) = await _crear_materia_con_preguntas_y_comision(client, session, admin_headers, 20)

            response = await client.post(
                "/sesiones-en-vivo",
                json={
                    "comision_id": comision_id,
                    "cantidad_preguntas": 10,
                    "tiempo_limite_por_pregunta_segundos": 30,
                },
                headers=docente_headers,
            )

        assert response.status_code == 201
        body = response.json()
        assert body["comision_id"] == comision_id
        assert body["materia_id"] == materia_id
        assert body["cantidad_preguntas"] == 10
        assert body["tiempo_limite_por_pregunta_segundos"] == 30
        assert body["estado"] == "EnEspera"
        assert "preguntas" not in body

        fila = (
            await session.execute(
                text(
                    "SELECT sequence_number, event_type, payload FROM events "
                    "WHERE aggregate_type = 'ActividadEvaluativaEnVivo' AND aggregate_id = :id"
                ),
                {"id": body["id"]},
            )
        ).one()
        assert fila.sequence_number == 1
        assert fila.event_type == "SesionEnVivoCreada"
        assert len(fila.payload["preguntas"]) == 10
        assert await _contar_streams_de_sesiones(session) == antes + 1

    async def test_filtra_por_unidad_y_tema(self, session, admin_headers):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            (
                _materia_id,
                comision_id,
                docente_headers,
            ) = await _crear_materia_con_preguntas_y_comision(
                client, session, admin_headers, 6, unidad="U9", tema="T9"
            )

            response = await client.post(
                "/sesiones-en-vivo",
                json={
                    "comision_id": comision_id,
                    "cantidad_preguntas": 4,
                    "tiempo_limite_por_pregunta_segundos": 20,
                    "unidad_tematica": "U9",
                    "tema": "T9",
                },
                headers=docente_headers,
            )

        assert response.status_code == 201
        assert response.json()["unidad_tematica"] == "U9"
        assert response.json()["tema"] == "T9"

    async def test_preguntas_insuficientes(self, session, admin_headers):
        antes = await _contar_streams_de_sesiones(session)
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            (
                _materia_id,
                comision_id,
                docente_headers,
            ) = await _crear_materia_con_preguntas_y_comision(client, session, admin_headers, 5)

            response = await client.post(
                "/sesiones-en-vivo",
                json={
                    "comision_id": comision_id,
                    "cantidad_preguntas": 10,
                    "tiempo_limite_por_pregunta_segundos": 30,
                },
                headers=docente_headers,
            )

        assert response.status_code == 422
        assert await _contar_streams_de_sesiones(session) == antes

    async def test_tiempo_limite_invalido(self, session, admin_headers):
        antes = await _contar_streams_de_sesiones(session)
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            (
                _materia_id,
                comision_id,
                docente_headers,
            ) = await _crear_materia_con_preguntas_y_comision(client, session, admin_headers, 20)

            response = await client.post(
                "/sesiones-en-vivo",
                json={
                    "comision_id": comision_id,
                    "cantidad_preguntas": 10,
                    "tiempo_limite_por_pregunta_segundos": 0,
                },
                headers=docente_headers,
            )

        assert response.status_code == 422
        assert "tiempo límite" in response.json()["detail"]
        assert await _contar_streams_de_sesiones(session) == antes

    async def test_comision_inexistente(self, docente_headers):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post(
                "/sesiones-en-vivo",
                json={
                    "comision_id": str(uuid.uuid4()),
                    "cantidad_preguntas": 10,
                    "tiempo_limite_por_pregunta_segundos": 30,
                },
                headers=docente_headers,
            )

        assert response.status_code == 404

    async def test_rechazo_por_rol_estudiante(self):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post(
                "/sesiones-en-vivo",
                json={
                    "comision_id": str(uuid.uuid4()),
                    "cantidad_preguntas": 10,
                    "tiempo_limite_por_pregunta_segundos": 30,
                },
                headers=_headers(uuid.uuid4(), TipoPerfil.ESTUDIANTE),
            )

        assert response.status_code == 403

    async def test_sin_token_se_rechaza(self):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post(
                "/sesiones-en-vivo",
                json={
                    "comision_id": str(uuid.uuid4()),
                    "cantidad_preguntas": 10,
                    "tiempo_limite_por_pregunta_segundos": 30,
                },
            )

        assert response.status_code in (401, 403)

    async def test_cantidad_preguntas_cero_se_rechaza_por_schema(self, docente_headers):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post(
                "/sesiones-en-vivo",
                json={
                    "comision_id": str(uuid.uuid4()),
                    "cantidad_preguntas": 0,
                    "tiempo_limite_por_pregunta_segundos": 30,
                },
                headers=docente_headers,
            )

        assert response.status_code == 422
