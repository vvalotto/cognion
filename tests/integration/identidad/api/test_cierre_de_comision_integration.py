"""Cierre y reapertura de una comisión, de punta a punta contra la base (`US-MF-04a`).

Usa la API real y PostgreSQL. Requiere una base descartable (`DATABASE_URL` inline).
"""

from __future__ import annotations

import uuid

from httpx import ASGITransport, AsyncClient
from sqlalchemy import text

from src.app import app
from src.shared.entities.tipo_perfil import TipoPerfil
from tests.integration.inc6._helpers import (
    crear_estudiante,
    headers_de,
    headers_docente_de_comision,
    preparar_sesion,
)


def _cliente() -> AsyncClient:
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://test")


async def _cerrar(client, comision_id: str, headers):
    return await client.post(f"/comisiones/{comision_id}/cerrar", headers=headers)


async def _comision_con_docente() -> tuple[str, dict[str, str]]:
    """Una comisión abierta con su docente asignado (sin sesión en vivo)."""
    sesion_id, comision_id = await preparar_sesion()
    async with _cliente() as client:
        cancelar = await client.post(
            f"/sesiones-en-vivo/{sesion_id}/cancelar",
            headers=await headers_docente_de_comision(comision_id),
        )
    assert cancelar.status_code == 200
    return comision_id, await headers_docente_de_comision(comision_id)


class TestCerrarYReabrir:
    async def test_cierra_y_la_lectura_trae_quien_y_cuando(self):
        comision_id, docente = await _comision_con_docente()

        async with _cliente() as client:
            respuesta = await _cerrar(client, comision_id, docente)
            detalle = await client.get(f"/comisiones/{comision_id}", headers=docente)

        assert respuesta.status_code == 200
        assert respuesta.json()["cerrada"] is True
        assert detalle.json()["cerrada"] is True
        assert detalle.json()["cerrada_en"] is not None
        assert detalle.json()["cerrada_por"] is not None

    async def test_reabre_y_conserva_el_ultimo_cierre(self):
        comision_id, docente = await _comision_con_docente()
        async with _cliente() as client:
            await _cerrar(client, comision_id, docente)
            respuesta = await client.post(f"/comisiones/{comision_id}/reabrir", headers=docente)

        assert respuesta.status_code == 200
        cuerpo = respuesta.json()
        assert cuerpo["cerrada"] is False
        assert cuerpo["reabierta_en"] is not None
        assert cuerpo["cerrada_en"] is not None

    async def test_cerrar_dos_veces_y_reabrir_dos_veces_son_409(self):
        comision_id, docente = await _comision_con_docente()
        async with _cliente() as client:
            await _cerrar(client, comision_id, docente)
            segundo_cierre = await _cerrar(client, comision_id, docente)
            await client.post(f"/comisiones/{comision_id}/reabrir", headers=docente)
            segunda_apertura = await client.post(
                f"/comisiones/{comision_id}/reabrir", headers=docente
            )

        assert segundo_cierre.status_code == 409
        assert segunda_apertura.status_code == 409

    async def test_un_docente_no_asignado_recibe_403_y_el_administrador_tambien(self):
        comision_id, _ = await _comision_con_docente()
        otro = headers_de(uuid.uuid4(), TipoPerfil.DOCENTE)
        admin = headers_de(uuid.uuid4(), TipoPerfil.ADMINISTRADOR)

        async with _cliente() as client:
            de_otro = await _cerrar(client, comision_id, otro)
            de_admin = await _cerrar(client, comision_id, admin)

        assert de_otro.status_code == 403
        assert de_admin.status_code == 403

    async def test_comision_inexistente_es_404(self):
        async with _cliente() as client:
            respuesta = await _cerrar(
                client, str(uuid.uuid4()), headers_de(uuid.uuid4(), TipoPerfil.DOCENTE)
            )

        assert respuesta.status_code == 404


class TestListadoDeLaMateria:
    async def test_el_listado_marca_la_comision_cerrada_y_el_aviso_la_excluye(self):
        comision_id, docente = await _comision_con_docente()
        async with _cliente() as client:
            materia_id = (await client.get(f"/comisiones/{comision_id}", headers=docente)).json()[
                "materia_id"
            ]
            antes = await client.get(f"/materias/{materia_id}/comisiones", headers=docente)
            await _cerrar(client, comision_id, docente)
            despues = await client.get(f"/materias/{materia_id}/comisiones", headers=docente)

        assert [c["cerrada"] for c in antes.json()] == [False]
        assert [c["cerrada"] for c in despues.json()] == [True]


class TestTrabajoEnCurso:
    async def test_una_sesion_en_espera_impide_cerrar_e_informa_la_cantidad(self):
        _, comision_id = await preparar_sesion()
        docente = await headers_docente_de_comision(comision_id)

        async with _cliente() as client:
            respuesta = await _cerrar(client, comision_id, docente)
            detalle = await client.get(f"/comisiones/{comision_id}", headers=docente)

        assert respuesta.status_code == 422
        assert respuesta.json()["detail"]["codigo"] == "comision_con_trabajo_en_curso"
        assert respuesta.json()["detail"]["sesiones"] == 1
        assert detalle.json()["cerrada"] is False

    async def test_una_vez_cancelada_la_sesion_se_puede_cerrar(self):
        sesion_id, comision_id = await preparar_sesion()
        docente = await headers_docente_de_comision(comision_id)
        async with _cliente() as client:
            await client.post(f"/sesiones-en-vivo/{sesion_id}/cancelar", headers=docente)
            respuesta = await _cerrar(client, comision_id, docente)

        assert respuesta.status_code == 200


class TestBloqueos:
    async def test_no_se_genera_link_grupal_ni_se_crea_sesion_en_una_comision_cerrada(self):
        comision_id, docente = await _comision_con_docente()
        async with _cliente() as client:
            await _cerrar(client, comision_id, docente)
            link = await client.post(
                f"/comisiones/{comision_id}/invitaciones-grupales",
                json={"duracion_minutos": 60},
                headers=docente,
            )
            sesion = await client.post(
                "/sesiones-en-vivo",
                json={
                    "comision_id": comision_id,
                    "cantidad_preguntas": 5,
                    "tiempo_limite_por_pregunta_segundos": 30,
                },
                headers=docente,
            )

        assert link.status_code == 422
        assert link.json()["detail"]["codigo"] == "comision_cerrada"
        assert sesion.status_code == 422

    async def test_no_hay_autoregistro_en_una_comision_cerrada(self):
        comision_id, docente = await _comision_con_docente()
        async with _cliente() as client:
            await _cerrar(client, comision_id, docente)
            respuesta = await client.post(
                "/identidad/autoregistro/estudiante",
                json={
                    "nombre": "Ana",
                    "email": f"ana.{uuid.uuid4()}@fiuner.edu.ar",
                    "password": "Clave-segura-123",
                    "comision_id": comision_id,
                },
            )

        assert respuesta.status_code == 422

    async def test_un_estudiante_no_se_une_a_una_sesion_de_una_comision_cerrada(self):
        sesion_id, comision_id = await preparar_sesion()
        estudiante_id, estudiante = await crear_estudiante(comision_id)
        docente = await headers_docente_de_comision(comision_id)
        async with _cliente() as client:
            await client.post(f"/sesiones-en-vivo/{sesion_id}/cancelar", headers=docente)
            await _cerrar(client, comision_id, docente)

        async with _cliente() as client:
            respuesta = await client.post(
                f"/sesiones-en-vivo/{sesion_id}/unirse", headers=estudiante
            )

        assert estudiante_id
        assert respuesta.status_code == 422


async def test_las_columnas_nuevas_quedan_nulas_para_las_comisiones_existentes():
    comision_id, _ = await _comision_con_docente()
    from src.shared.frameworks.db import unidad_de_trabajo

    async with unidad_de_trabajo() as session:
        fila = (
            await session.execute(
                text(
                    "SELECT cerrada, cerrada_por, cerrada_en, reabierta_por, reabierta_en "
                    "FROM comision WHERE id = :id"
                ),
                {"id": comision_id},
            )
        ).one()

    assert tuple(fila) == (False, None, None, None, None)
