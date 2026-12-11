"""`US-RT-04` contra la API y la base: intentos fallidos atómicos, contraseña máxima y correo normalizado.

Reproduce `IDE-DI-01` (ráfaga de intentos), `IDE-DI-04` (contraseña larga), `IDE-DI-07` (correo con
mayúsculas) y `IDE-DI-08` (nombre largo) de la revisión técnica de 2026-12, y la migración de correos.
"""

from __future__ import annotations

import asyncio
import uuid

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import text

from src.app import app
from src.identidad.entities.usuario import Usuario
from src.identidad.frameworks.migraciones.correos_en_minusculas import (
    RESTRICCION,
    CorreosEnConflicto,
    pasar_correos_a_minusculas,
    quitar_restriccion,
)
from src.identidad.frameworks.repositories.usuario_repository import SQLAlchemyUsuarioRepository
from src.identidad.frameworks.security.password_hasher import BcryptPasswordHasher
from src.shared.entities.tipo_perfil import TipoPerfil
from src.shared.frameworks.db import unidad_de_trabajo
from tests.integration.inc6._helpers import headers_de

pytestmark = pytest.mark.historia("US-RT-04")

CLAVE = "Docente#2026-ok"


@pytest.fixture
async def docente(session):
    """Un docente con correo único y contraseña conocida."""
    email = f"docente.{uuid.uuid4()}@fiuner.edu.ar"
    usuario = Usuario.crear(
        "Docente", email, BcryptPasswordHasher().hash(CLAVE), TipoPerfil.DOCENTE
    )
    await SQLAlchemyUsuarioRepository(session).guardar(usuario)
    await session.commit()
    return usuario


async def _contadores(usuario_id: uuid.UUID) -> tuple[int, int, bool]:
    async with unidad_de_trabajo() as session:
        fila = (
            await session.execute(
                text(
                    "SELECT intentos_fallidos_login, intentos_fallidos_password, bloqueada "
                    "FROM usuario WHERE id = CAST(:id AS uuid)"
                ),
                {"id": str(usuario_id)},
            )
        ).one()
    return fila[0], fila[1], fila[2]


async def _rafaga(cantidad: int, pedido):
    """Lanza `cantidad` pedidos a la vez y devuelve sus respuestas."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        return await asyncio.gather(*(pedido(client) for _ in range(cantidad)))


async def _ingresar(client: AsyncClient, email: str, password: str):
    return await client.post("/identidad/login", json={"email": email, "password": password})


async def test_reproduccion_ide_di_01_una_rafaga_de_claves_erroneas_bloquea_la_cuenta(docente):
    respuestas = await _rafaga(30, lambda c: _ingresar(c, docente.email, "incorrecta"))

    intentos, _, bloqueada = await _contadores(docente.id)
    contados = sum(1 for r in respuestas if r.status_code == 401)
    assert bloqueada is True
    assert intentos >= 3
    assert intentos == contados, (intentos, contados)  # antes quedaba en 1


async def test_despues_de_la_rafaga_la_clave_correcta_se_rechaza(docente):
    await _rafaga(30, lambda c: _ingresar(c, docente.email, "incorrecta"))

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        respuesta = await _ingresar(client, docente.email, CLAVE)

    assert respuesta.status_code == 403, respuesta.text


async def test_una_rafaga_de_claves_actuales_erroneas_al_cambiar_la_contrasena_bloquea(docente):
    headers = headers_de(docente.id, TipoPerfil.DOCENTE)

    async def cambiar(client: AsyncClient):
        return await client.put(
            "/usuarios/me/password",
            headers=headers,
            json={"password_actual": "incorrecta", "password_nueva": "Nueva#Clave-2027"},
        )

    respuestas = await _rafaga(30, cambiar)

    _, intentos, bloqueada = await _contadores(docente.id)
    contados = sum(1 for r in respuestas if r.status_code == 401)
    assert bloqueada is True
    assert intentos >= 3
    assert intentos == contados, (intentos, contados)


async def test_reproduccion_ide_di_04_una_clave_larga_no_da_500(docente):
    admin = headers_de(uuid.uuid4(), TipoPerfil.ADMINISTRADOR)
    larga = "Aa1!" + "x" * 80
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        alta = await client.post(
            "/usuarios",
            headers=admin,
            json={
                "nombre": "Larga",
                "email": f"larga.{uuid.uuid4()}@fiuner.edu.ar",
                "password": larga,
                "perfil": "docente",
            },
        )
        ingreso = await _ingresar(client, docente.email, larga)

    assert alta.status_code == 422, alta.text
    assert "72" in alta.text
    assert ingreso.status_code == 401, ingreso.text
    assert (await _contadores(docente.id))[0] == 1


async def test_reproduccion_ide_di_07_el_correo_no_distingue_mayusculas(docente):
    admin = headers_de(uuid.uuid4(), TipoPerfil.ADMINISTRADOR)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        ingreso = await _ingresar(client, docente.email.upper(), CLAVE)
        repetida = await client.post(
            "/usuarios",
            headers=admin,
            json={
                "nombre": "Otra",
                "email": docente.email.upper(),
                "password": CLAVE,
                "perfil": "docente",
            },
        )

    assert ingreso.status_code == 200, ingreso.text
    assert repetida.status_code == 409, repetida.text


async def test_un_correo_sin_arroba_se_rechaza_y_no_crea_la_cuenta():
    admin = headers_de(uuid.uuid4(), TipoPerfil.ADMINISTRADOR)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        respuesta = await client.post(
            "/usuarios",
            headers=admin,
            json={"nombre": "Ana", "email": "ana.x.com", "password": CLAVE, "perfil": "docente"},
        )

    assert respuesta.status_code == 422, respuesta.text
    async with unidad_de_trabajo() as session:
        cuentas = (
            await session.execute(text("SELECT count(*) FROM usuario WHERE email = 'ana.x.com'"))
        ).scalar_one()
    assert cuentas == 0


async def test_reproduccion_ide_di_08_un_nombre_de_300_caracteres_al_editar_da_422(docente):
    admin = headers_de(uuid.uuid4(), TipoPerfil.ADMINISTRADOR)
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        respuesta = await client.patch(
            f"/usuarios/{docente.id}",
            headers=admin,
            json={"nombre": "N" * 300, "email": docente.email},
        )

    assert respuesta.status_code == 422, respuesta.text


# --- Migración de correos a minúsculas ---


async def _sin_restriccion_para_sembrar():
    """Quita la restricción para poder sembrar correos con mayúsculas, como los datos anteriores."""
    async with unidad_de_trabajo() as session:
        await (await session.connection()).run_sync(quitar_restriccion)


async def _insertar(correo: str) -> str:
    cuenta = uuid.uuid4()
    async with unidad_de_trabajo() as session:
        await session.execute(
            text(
                "INSERT INTO usuario (id, nombre, email, password_hash, bloqueada, "
                "intentos_fallidos_login, intentos_fallidos_password, creado_en, deshabilitada) "
                "VALUES (CAST(:id AS uuid), 'X', :email, 'h', false, 0, 0, now(), false)"
            ),
            {"id": str(cuenta), "email": correo},
        )
        await session.execute(
            text("INSERT INTO docente (id) VALUES (CAST(:id AS uuid))"), {"id": str(cuenta)}
        )
    return str(cuenta)


async def _migrar() -> None:
    async with unidad_de_trabajo() as session:
        await (await session.connection()).run_sync(pasar_correos_a_minusculas)


async def _correos() -> set[str]:
    async with unidad_de_trabajo() as session:
        return {
            fila[0] for fila in (await session.execute(text("SELECT email FROM usuario"))).all()
        }


@pytest.fixture
async def sin_restriccion():
    """Deja la restricción puesta al terminar, pase lo que pase."""
    await _sin_restriccion_para_sembrar()
    yield
    async with unidad_de_trabajo() as session:
        await session.execute(text("DELETE FROM docente"))
        await session.execute(text("DELETE FROM usuario"))
    await _migrar()


async def test_la_migracion_pasa_los_correos_a_minusculas(sin_restriccion):
    await _insertar("Ana@X.com")
    await _insertar("beto@x.com")

    await _migrar()

    assert await _correos() == {"ana@x.com", "beto@x.com"}
    async with unidad_de_trabajo() as session:
        existe = (
            await session.execute(
                text("SELECT count(*) FROM pg_constraint WHERE conname = :n"), {"n": RESTRICCION}
            )
        ).scalar_one()
    assert existe == 1
    # Ya no se pueden guardar correos con mayúsculas.
    with pytest.raises(Exception, match=RESTRICCION):
        await _insertar("Otra@X.com")
    await _sin_restriccion_para_sembrar()


async def test_la_migracion_con_correos_que_colisionan_aborta_sin_cambiar_nada(sin_restriccion):
    una = await _insertar("Ana@x.com")
    otra = await _insertar("ana@x.com")

    with pytest.raises(CorreosEnConflicto) as error:
        await _migrar()

    assert set(error.value.conflictos["ana@x.com"]) == {una, otra}
    assert una in str(error.value) and otra in str(error.value)
    assert await _correos() == {"Ana@x.com", "ana@x.com"}
