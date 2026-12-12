"""Apoyo de los tests de altas y bajas de comisiones, contra la API y la base (`US-RT-05`)."""

from __future__ import annotations

import asyncio
import uuid
from dataclasses import dataclass

from httpx import ASGITransport, AsyncClient, Response
from sqlalchemy import text

from src.app import app
from src.identidad.entities.comision import Comision
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.repositories.comision_repository import SQLAlchemyComisionRepository
from src.identidad.frameworks.repositories.usuario_repository import SQLAlchemyUsuarioRepository
from src.identidad.frameworks.security.password_hasher import BcryptPasswordHasher
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.conftest import _limpiar_tablas_identidad
from tests.integration.inc6._helpers import headers_de
from tests.step_defs.actividad_evaluativa._eliminacion_api import limpiar

CLAVE = "Segura-Clave-2026!"


@dataclass
class Aula:
    """Una comisión con su docente asignado, sin estudiantes."""

    materia_id: str
    comision_id: str
    docente_id: uuid.UUID
    admin: dict[str, str]
    docente: dict[str, str]


async def limpiar_todo() -> None:
    """Vacía Identidad (con sus invitaciones) y lo que cuelga de las comisiones."""
    await _limpiar_tablas_identidad()
    await limpiar()


async def pedir(metodo: str, ruta: str, headers: dict[str, str] | None = None, **kw) -> Response:
    """Un pedido a la aplicación."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        return await client.request(metodo, ruta, headers=headers or {}, **kw)


async def crear_aula() -> Aula:
    """Materia, administrador, comisión y docente asignado, directo en la base."""
    admin_headers = headers_de(uuid.uuid4(), TipoPerfil.ADMINISTRADOR)
    creada = await pedir("POST", "/materias", admin_headers, json={"nombre": f"M {uuid.uuid4()}"})
    materia_id = creada.json()["id"]
    async with unidad_de_trabajo() as session:
        hasher = BcryptPasswordHasher()
        repo = SQLAlchemyUsuarioRepository(session)
        admin = Usuario.crear(
            "Admin", f"a.{uuid.uuid4()}@fiuner.edu.ar", hasher.hash("x"), TipoPerfil.ADMINISTRADOR
        )
        docente = Usuario.crear(
            "Docente", f"d.{uuid.uuid4()}@fiuner.edu.ar", hasher.hash("x"), TipoPerfil.DOCENTE
        )
        await repo.guardar(admin)
        await repo.guardar(docente)
        comisiones = SQLAlchemyComisionRepository(session)
        comision = Comision.crear(uuid.UUID(materia_id), "lu 10-12", admin.id)
        await comisiones.guardar(comision)
        comision.asignar_docente(docente.id)
        await comisiones.actualizar(comision)
    return Aula(
        materia_id=materia_id,
        comision_id=str(comision.id),
        docente_id=docente.id,
        admin=headers_de(admin.id, TipoPerfil.ADMINISTRADOR),
        docente=headers_de(docente.id, TipoPerfil.DOCENTE),
    )


async def dar_de_baja(comision_id: str) -> None:
    """Deshabilita la comisión directo en la base (la baja lógica del administrador)."""
    async with unidad_de_trabajo() as session:
        repo = SQLAlchemyComisionRepository(session)
        comision = await repo.obtener_por_id(uuid.UUID(comision_id))
        assert comision is not None
        comision.deshabilitar()
        await repo.actualizar(comision)


async def invitar(aula: Aula) -> dict:
    """Una invitación individual del docente de la comisión."""
    respuesta = await pedir(
        "POST",
        f"/comisiones/{aula.comision_id}/invitaciones",
        aula.docente,
        json={"docente_id": str(aula.docente_id)},
    )
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()


def registro(token: str, email: str | None = None) -> dict:
    """Cuerpo de un registro por invitación."""
    return {
        "token": token,
        "nombre": "Estudiante",
        "email": email or f"e.{uuid.uuid4()}@fiuner.edu.ar",
        "password": CLAVE,
    }


async def registrar(token: str, email: str | None = None) -> Response:
    """Registra un estudiante con la invitación."""
    return await pedir("POST", "/identidad/registro", json=registro(token, email))


async def registrar_juntos(token: str, cantidad: int) -> list[Response]:
    """`cantidad` registros con correos distintos y el mismo link, a la vez."""
    return await asyncio.gather(*(registrar(token) for _ in range(cantidad)))


async def contar(tabla: str, donde: str = "TRUE", **params) -> int:
    """Cantidad de filas de `tabla` que cumplen `donde`."""
    async with unidad_de_trabajo() as session:
        resultado = await session.execute(
            text(f"SELECT count(*) FROM {tabla} WHERE {donde}"), params
        )
        return resultado.scalar_one()


def admin_suelto() -> dict[str, str]:
    """Headers de un administrador cualquiera (el rol alcanza para estos pedidos)."""
    return headers_de(uuid.uuid4(), TipoPerfil.ADMINISTRADOR)


async def sin_estudiantes() -> None:
    """Quita a los estudiantes que dejó armar `preparar_aula`, para probar una comisión sin ellos."""
    async with unidad_de_trabajo() as session:
        await session.execute(text("DELETE FROM estudiante"))
        await session.execute(
            text(
                "DELETE FROM usuario WHERE id NOT IN "
                "(SELECT id FROM docente UNION SELECT id FROM administrador)"
            )
        )


async def sin_sesiones() -> None:
    """Quita las sesiones en vivo que dejó armar `preparar_aula`."""
    async with unidad_de_trabajo() as session:
        await session.execute(
            text("DELETE FROM events WHERE aggregate_type = 'ActividadEvaluativaEnVivo'")
        )
