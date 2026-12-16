import uuid
from datetime import UTC, datetime, timedelta

from httpx import ASGITransport, AsyncClient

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
from tests._estudiantes import estudiante_en, guardar_usuario
from tests.integration.conftest import asignar_docente_a_materia


def _headers_para(usuario: Usuario) -> dict[str, str]:
    jwt_vo = PyJWTIssuer().emitir(usuario.id, usuario.tipo_perfil)
    return {"Authorization": f"Bearer {jwt_vo.token}"}


async def _crear_estudiante(session) -> tuple[Usuario, dict[str, str]]:
    hasher = BcryptPasswordHasher()
    usuario_repo = SQLAlchemyUsuarioRepository(session)
    comision_repo = SQLAlchemyComisionRepository(session)

    admin = Usuario.crear(
        "Admin", f"admin.{uuid.uuid4()}@fiuner.edu.ar", hasher.hash("x"), TipoPerfil.ADMINISTRADOR
    )
    await usuario_repo.guardar(admin)
    await session.commit()
    comision = Comision.crear(uuid.uuid4(), "lu 10-12", admin.id)
    await comision_repo.guardar(comision)
    await session.commit()

    estudiante = estudiante_en(
        "Estudiante", f"estudiante.{uuid.uuid4()}@fiuner.edu.ar", hasher.hash("x"), comision.id
    )
    await guardar_usuario(usuario_repo, estudiante)
    await session.commit()
    return estudiante, _headers_para(estudiante)


async def _crear_materia_con_preguntas(
    client: AsyncClient, admin_headers: dict, docente_headers: dict, cantidad: int
) -> str:
    nombre = f"Ingeniería de Software {uuid.uuid4()}"
    creada = await client.post("/materias", json={"nombre": nombre}, headers=admin_headers)
    banco_id = creada.json()["banco_id"]
    await asignar_docente_a_materia(creada.json()["id"], docente_headers)

    for i in range(cantidad):
        await client.post(
            "/preguntas/verdadero-falso",
            json={
                "banco_id": banco_id,
                "texto": f"Pregunta {i}",
                "respuesta_correcta": True,
                "unidad_tematica": "Unidad 1",
                "tema": "Tema",
                "dificultad": "medio",
                "importancia": "alto",
            },
            headers=docente_headers,
        )

    return creada.json()["id"]


async def _crear_actividad(
    client: AsyncClient,
    docente_headers: dict,
    materia_id: str,
    cantidad_preguntas: int,
    apertura: datetime,
    cierre: datetime,
) -> str:
    response = await client.post(
        "/actividades",
        json={
            "materia_id": materia_id,
            "fecha_apertura": apertura.isoformat(),
            "fecha_cierre": cierre.isoformat(),
            "cantidad_preguntas": cantidad_preguntas,
            "cantidad_intentos_permitidos": 1,
        },
        headers=docente_headers,
    )
    return response.json()["id"]


class TestModificarPeriodoDisponibilidadAPIIntegration:
    """Escenarios de `tests/features/inc3/US-3.3.1-modificar-periodo-disponibilidad.feature`."""

    async def test_docente_extiende_el_plazo(self, docente_headers, admin_headers):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            materia_id = await _crear_materia_con_preguntas(
                client, admin_headers, docente_headers, 20
            )
            apertura = datetime.now(UTC)
            cierre = apertura + timedelta(days=7)
            actividad_id = await _crear_actividad(
                client, docente_headers, materia_id, 10, apertura, cierre
            )
            nueva_fecha_cierre = cierre + timedelta(days=3)

            response = await client.patch(
                f"/actividades/{actividad_id}/periodo",
                json={"nueva_fecha_cierre": nueva_fecha_cierre.isoformat()},
                headers=docente_headers,
            )

        assert response.status_code == 200
        data = response.json()
        assert data["id"] == actividad_id
        assert datetime.fromisoformat(data["fecha_cierre"]) == nueva_fecha_cierre

    async def test_docente_acorta_el_plazo_sin_evaluaciones_activas(
        self, docente_headers, admin_headers
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            materia_id = await _crear_materia_con_preguntas(
                client, admin_headers, docente_headers, 20
            )
            apertura = datetime.now(UTC)
            cierre = apertura + timedelta(days=7)
            actividad_id = await _crear_actividad(
                client, docente_headers, materia_id, 10, apertura, cierre
            )
            nueva_fecha_cierre = cierre - timedelta(hours=1)

            response = await client.patch(
                f"/actividades/{actividad_id}/periodo",
                json={"nueva_fecha_cierre": nueva_fecha_cierre.isoformat()},
                headers=docente_headers,
            )

        assert response.status_code == 200
        assert datetime.fromisoformat(response.json()["fecha_cierre"]) == nueva_fecha_cierre

    async def test_rechazo_al_acortar_con_evaluacion_en_curso(
        self, session, docente_headers, admin_headers
    ):
        _estudiante, estudiante_headers = await _crear_estudiante(session)
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            materia_id = await _crear_materia_con_preguntas(
                client, admin_headers, docente_headers, 20
            )
            apertura = datetime.now(UTC) - timedelta(days=1)
            cierre = apertura + timedelta(days=7)
            actividad_id = await _crear_actividad(
                client, docente_headers, materia_id, 10, apertura, cierre
            )
            await client.post(
                "/evaluaciones",
                json={"actividad_id": actividad_id},
                headers=estudiante_headers,
            )
            nueva_fecha_cierre = cierre - timedelta(hours=1)

            response = await client.patch(
                f"/actividades/{actividad_id}/periodo",
                json={"nueva_fecha_cierre": nueva_fecha_cierre.isoformat()},
                headers=docente_headers,
            )

        assert response.status_code == 422

    async def test_rechazo_por_periodo_invalido(self, docente_headers, admin_headers):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            materia_id = await _crear_materia_con_preguntas(
                client, admin_headers, docente_headers, 20
            )
            apertura = datetime.now(UTC)
            cierre = apertura + timedelta(days=7)
            actividad_id = await _crear_actividad(
                client, docente_headers, materia_id, 10, apertura, cierre
            )

            response = await client.patch(
                f"/actividades/{actividad_id}/periodo",
                json={"nueva_fecha_cierre": (apertura - timedelta(hours=1)).isoformat()},
                headers=docente_headers,
            )

        assert response.status_code == 422

    async def test_rechazo_por_actividad_inexistente(self, docente_headers):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.patch(
                f"/actividades/{uuid.uuid4()}/periodo",
                json={"nueva_fecha_cierre": datetime.now(UTC).isoformat()},
                headers=docente_headers,
            )

        assert response.status_code == 404

    async def test_rechazo_sin_autenticacion(self, docente_headers, admin_headers):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            materia_id = await _crear_materia_con_preguntas(
                client, admin_headers, docente_headers, 20
            )
            apertura = datetime.now(UTC)
            cierre = apertura + timedelta(days=7)
            actividad_id = await _crear_actividad(
                client, docente_headers, materia_id, 10, apertura, cierre
            )

            response = await client.patch(
                f"/actividades/{actividad_id}/periodo",
                json={"nueva_fecha_cierre": (cierre + timedelta(days=1)).isoformat()},
            )

        assert response.status_code == 401

    async def test_rechazo_con_rol_insuficiente(self, docente_headers, admin_headers):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            materia_id = await _crear_materia_con_preguntas(
                client, admin_headers, docente_headers, 20
            )
            apertura = datetime.now(UTC)
            cierre = apertura + timedelta(days=7)
            actividad_id = await _crear_actividad(
                client, docente_headers, materia_id, 10, apertura, cierre
            )

            response = await client.patch(
                f"/actividades/{actividad_id}/periodo",
                json={"nueva_fecha_cierre": (cierre + timedelta(days=1)).isoformat()},
                headers=admin_headers,
            )

        assert response.status_code == 403
